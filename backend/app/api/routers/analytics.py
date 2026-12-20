from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import RepairWorkOrder, RoadReport, User, UserRole, WorkOrderStatus

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/contractors")
def contractor_performance(db: Session = Depends(get_db)):
    contractors = db.scalars(select(User).where(User.role == UserRole.CONTRACTOR)).all()
    orders = db.scalars(select(RepairWorkOrder)).all()

    metrics = []
    for c in contractors:
        c_orders = [o for o in orders if o.contractor_id == c.id]
        completed = [o for o in c_orders if o.completed_at is not None]
        verified = [o for o in c_orders if o.verified_passed is not None]
        passed = [o for o in verified if o.verified_passed]
        avg_hours = (
            round(
                sum((o.completed_at - o.assigned_at).total_seconds() / 3600.0 for o in completed)
                / len(completed),
                1,
            )
            if completed
            else 0.0
        )
        deltas = [o.quality_delta_score for o in c_orders if o.quality_delta_score is not None]
        metrics.append(
            {
                "contractor_id": c.id,
                "contractor_name": c.company_name or c.full_name,
                "total_assigned": len(c_orders),
                "active_jobs": sum(
                    1
                    for o in c_orders
                    if o.status in (WorkOrderStatus.ASSIGNED, WorkOrderStatus.IN_PROGRESS)
                ),
                "completed_jobs": len(completed),
                "verification_pass_rate": round((len(passed) / len(verified)) * 100.0, 1)
                if verified
                else 100.0,
                "avg_turnaround_hours": avg_hours,
                "avg_surface_improvement": round(sum(deltas) / len(deltas), 1) if deltas else 0.0,
            }
        )

    reports = db.scalars(select(RoadReport)).all()
    return {
        "total_reports": len(reports),
        "avg_severity": round(sum(r.severity_score for r in reports) / len(reports), 1)
        if reports
        else 0.0,
        "verified_repairs": sum(1 for r in reports if r.status.value == "VERIFIED"),
        "contractors": metrics,
    }
