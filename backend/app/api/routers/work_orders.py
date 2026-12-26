from datetime import datetime, timezone
from uuid import uuid4
import cv2
import numpy as np
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.core.storage import storage
from app.models.entities import (
    RepairWorkOrder,
    ReportStatus,
    RoadReport,
    User,
    UserRole,
    WorkOrderStatus,
)
from app.schemas.dto import WorkOrderAssignRequest, WorkOrderOut, WorkOrderVerifyRequest
from app.services.detector import compute_repair_improvement

router = APIRouter(prefix="/work-orders", tags=["work-orders"])


def _to_wo_out(wo: RepairWorkOrder) -> WorkOrderOut:
    return WorkOrderOut(
        id=wo.id,
        report_id=wo.report_id,
        report_code=wo.report.code if wo.report else None,
        report_title=wo.report.title if wo.report else None,
        contractor_id=wo.contractor_id,
        contractor_name=wo.contractor.company_name or wo.contractor.full_name if wo.contractor else None,
        status=wo.status,
        instructions=wo.instructions,
        before_url=storage.presigned_url(wo.report.media_key) if wo.report else None,
        after_url=storage.presigned_url(wo.after_media_key),
        repair_notes=wo.repair_notes,
        quality_delta_score=wo.quality_delta_score,
        verified_passed=wo.verified_passed,
        assigned_at=wo.assigned_at,
        completed_at=wo.completed_at,
        verified_at=wo.verified_at,
    )


@router.post("", response_model=WorkOrderOut, status_code=status.HTTP_201_CREATED)
def assign_work_order(
    payload: WorkOrderAssignRequest,
    actor: User = Depends(require_roles(UserRole.INSPECTOR, UserRole.DISPATCHER, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    report = db.get(RoadReport, payload.report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Road report not found")
    if report.status == ReportStatus.VERIFIED:
        raise HTTPException(status_code=409, detail="Report is already verified")
    contractor = db.get(User, payload.contractor_id)
    if not contractor or contractor.role != UserRole.CONTRACTOR:
        raise HTTPException(status_code=400, detail="Target user is not a registered contractor")

    wo = RepairWorkOrder(
        report_id=report.id,
        contractor_id=contractor.id,
        assigned_by_id=actor.id,
        instructions=payload.instructions.strip(),
        status=WorkOrderStatus.ASSIGNED,
    )
    report.status = ReportStatus.DISPATCHED
    db.add(wo)
    db.commit()
    db.refresh(wo)
    return _to_wo_out(wo)


@router.get("", response_model=list[WorkOrderOut])
def list_work_orders(
    user: User = Depends(
        require_roles(UserRole.INSPECTOR, UserRole.DISPATCHER, UserRole.CONTRACTOR, UserRole.ADMIN)
    ),
    db: Session = Depends(get_db),
):
    stmt = select(RepairWorkOrder).order_by(RepairWorkOrder.assigned_at.desc())
    if user.role == UserRole.CONTRACTOR:
        stmt = stmt.where(RepairWorkOrder.contractor_id == user.id)
    rows = db.scalars(stmt).all()
    return [_to_wo_out(wo) for wo in rows]


@router.post("/{work_order_id}/complete", response_model=WorkOrderOut)
async def submit_after_evidence(
    work_order_id: str,
    repair_notes: str = Form(min_length=4),
    after_photo: UploadFile = File(...),
    actor: User = Depends(require_roles(UserRole.CONTRACTOR, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    wo = db.get(RepairWorkOrder, work_order_id)
    if not wo:
        raise HTTPException(status_code=404, detail="Work order not found")
    if actor.role == UserRole.CONTRACTOR and wo.contractor_id != actor.id:
        raise HTTPException(status_code=403, detail="Contractors may only update own work orders")
    if wo.status not in (WorkOrderStatus.ASSIGNED, WorkOrderStatus.IN_PROGRESS, WorkOrderStatus.REWORK_REQUIRED):
        raise HTTPException(status_code=409, detail=f"Cannot complete work order in status {wo.status.value}")

    after_bytes = await after_photo.read()
    if len(after_bytes) < 32:
        raise HTTPException(status_code=400, detail="After-repair photo is invalid")
    if cv2.imdecode(np.frombuffer(after_bytes, dtype=np.uint8), cv2.IMREAD_COLOR) is None:
        raise HTTPException(status_code=400, detail="After-repair photo could not be decoded")

    after_key = f"after/{wo.id}-{uuid4()}.jpg"
    storage.upload_bytes(after_key, after_bytes, after_photo.content_type or "image/jpeg")

    quality_delta = None
    if wo.report and wo.report.media_type == "IMAGE":
        try:
            before_bytes = storage.download_bytes(wo.report.media_key)
            quality_delta = compute_repair_improvement(before_bytes, after_bytes)
        except Exception:
            quality_delta = None

    wo.after_media_key = after_key
    wo.repair_notes = repair_notes.strip()
    wo.quality_delta_score = quality_delta
    wo.status = WorkOrderStatus.REPAIRED
    wo.completed_at = datetime.now(timezone.utc)
    if wo.report:
        wo.report.status = ReportStatus.IN_REPAIR
    db.commit()
    db.refresh(wo)
    return _to_wo_out(wo)


@router.post("/{work_order_id}/verify", response_model=WorkOrderOut)
def verify_repair(
    work_order_id: str,
    payload: WorkOrderVerifyRequest,
    _: User = Depends(require_roles(UserRole.INSPECTOR, UserRole.DISPATCHER, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    wo = db.get(RepairWorkOrder, work_order_id)
    if not wo:
        raise HTTPException(status_code=404, detail="Work order not found")
    if wo.status != WorkOrderStatus.REPAIRED:
        raise HTTPException(status_code=409, detail="Work order must be REPAIRED before verification")

    wo.verified_passed = payload.approved
    wo.verified_at = datetime.now(timezone.utc)
    wo.status = WorkOrderStatus.VERIFIED if payload.approved else WorkOrderStatus.REWORK_REQUIRED
    if payload.notes:
        wo.repair_notes = f"{wo.repair_notes or ''} | Inspector: {payload.notes}".strip(" |")
    if wo.report:
        wo.report.status = (
            ReportStatus.VERIFIED if payload.approved else ReportStatus.REWORK_REQUIRED
        )
    db.commit()
    db.refresh(wo)
    return _to_wo_out(wo)
