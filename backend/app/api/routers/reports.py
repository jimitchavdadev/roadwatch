from typing import Literal
from uuid import uuid4
import cv2
import numpy as np
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.storage import storage
from app.models.entities import ReportStatus, RoadReport, User
from app.schemas.dto import ReportOut
from app.workers.tasks import analyze_report_media

router = APIRouter(prefix="/reports", tags=["reports"])
MAX_MEDIA_BYTES = 25 * 1024 * 1024


def _to_out(r: RoadReport) -> ReportOut:
    return ReportOut(
        id=r.id,
        code=r.code,
        title=r.title,
        description=r.description,
        road_name=r.road_name,
        road_class=r.road_class,
        latitude=r.latitude,
        longitude=r.longitude,
        media_type=r.media_type,
        media_url=storage.presigned_url(r.media_key),
        annotated_url=storage.presigned_url(r.annotated_key),
        defect_type=r.defect_type,
        severity_score=r.severity_score,
        confidence=r.confidence,
        detected_count=r.detected_count,
        status=r.status,
        created_at=r.created_at,
    )


@router.post("", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
async def create_report(
    title: str = Form(min_length=4, max_length=180),
    description: str = Form(min_length=6),
    road_name: str = Form(min_length=3, max_length=180),
    road_class: Literal["HIGHWAY", "ARTERIAL", "LOCAL"] = Form("ARTERIAL"),
    latitude: float = Form(ge=-90, le=90),
    longitude: float = Form(ge=-180, le=180),
    media: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    raw_bytes = await media.read()
    if len(raw_bytes) < 32:
        raise HTTPException(status_code=400, detail="Uploaded media file is empty or too small")
    if len(raw_bytes) > MAX_MEDIA_BYTES:
        raise HTTPException(status_code=413, detail="Uploaded media exceeds 25 MB limit")

    is_video = (media.content_type or "").startswith("video/") or (
        (media.filename or "").lower().endswith((".mp4", ".avi", ".mov", ".webm"))
    )
    if not is_video:
        img = cv2.imdecode(np.frombuffer(raw_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="Uploaded image file could not be decoded")

    media_type = "VIDEO" if is_video else "IMAGE"
    ext = "mp4" if is_video else "jpg"
    object_key = f"raw/{uuid4()}.{ext}"
    storage.upload_bytes(object_key, raw_bytes, media.content_type or "application/octet-stream")

    seq = (db.scalar(select(func.count(RoadReport.id))) or 0) + 1
    code = f"RW-2026-{seq:04d}"
    report = RoadReport(
        code=code,
        title=title.strip(),
        description=description.strip(),
        road_name=road_name.strip(),
        road_class=road_class,
        latitude=latitude,
        longitude=longitude,
        media_key=object_key,
        media_type=media_type,
        status=ReportStatus.SUBMITTED,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    db.execute(
        text("UPDATE road_reports SET location = ST_SetSRID(ST_MakePoint(:lng, :lat), 4326) WHERE id = :id"),
        {"lng": longitude, "lat": latitude, "id": report.id},
    )
    db.commit()

    analyze_report_media.delay(report.id)
    db.expire(report)
    refreshed = db.get(RoadReport, report.id)
    return _to_out(refreshed or report)


@router.get("", response_model=list[ReportOut])
def list_reports(
    status_filter: ReportStatus | None = Query(default=None, alias="status"),
    min_severity: float = Query(default=0.0, ge=0.0, le=100.0),
    db: Session = Depends(get_db),
):
    stmt = select(RoadReport).where(RoadReport.severity_score >= min_severity)
    if status_filter:
        stmt = stmt.where(RoadReport.status == status_filter)
    stmt = stmt.order_by(RoadReport.severity_score.desc(), RoadReport.created_at.desc())
    rows = db.scalars(stmt).all()
    return [_to_out(r) for r in rows]


@router.get("/heatmap")
def get_gis_heatmap(db: Session = Depends(get_db)):
    rows = db.execute(
        text(
            """
            SELECT
                ST_Y(ST_SnapToGrid(location, 0.004)) AS lat,
                ST_X(ST_SnapToGrid(location, 0.004)) AS lng,
                COUNT(*)::int AS defect_count,
                ROUND(AVG(severity_score)::numeric, 1)::float AS avg_severity,
                MAX(severity_score)::float AS max_severity
            FROM road_reports
            WHERE location IS NOT NULL
            GROUP BY ST_SnapToGrid(location, 0.004)
            ORDER BY max_severity DESC
            """
        )
    ).mappings().all()
    return {"cells": [dict(row) for row in rows]}


@router.get("/{report_id}", response_model=ReportOut)
def get_report(report_id: str, db: Session = Depends(get_db)):
    report = db.get(RoadReport, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Road report not found")
    return _to_out(report)


@router.post("/{report_id}/reanalyze", response_model=ReportOut)
def reanalyze_report(
    report_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(RoadReport, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Road report not found")
    analyze_report_media.delay(report.id)
    db.expire(report)
    return _to_out(db.get(RoadReport, report.id) or report)
