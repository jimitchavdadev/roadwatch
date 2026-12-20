from datetime import datetime, timedelta, timezone
import cv2
import numpy as np
from sqlalchemy import select, text

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.core.storage import storage
from app.models.entities import (
    RepairWorkOrder,
    ReportStatus,
    RoadReport,
    User,
    UserRole,
    WorkOrderStatus,
)
from app.services.detector import analyze_road_frame, compute_repair_improvement


def make_road_sample(damaged: bool = True, seed: int = 1) -> bytes:
    rng = np.random.default_rng(seed)
    img = np.full((240, 320, 3), (125, 128, 132), dtype=np.uint8)
    noise = rng.integers(-12, 12, size=img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    if damaged:
        cv2.ellipse(img, (160, 125), (52, 34), 12, 0, 360, (32, 34, 38), -1)
        cv2.ellipse(img, (160, 125), (54, 36), 12, 0, 360, (68, 70, 74), 3)
        cv2.line(img, (90, 95), (230, 165), (38, 40, 44), 2)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def seed() -> None:
    db = SessionLocal()
    try:
        pw = hash_password("RoadWatch!2026")
        users_spec = [
            ("inspector@roadwatch.gov", "Elena Ortiz (Lead Inspector)", UserRole.INSPECTOR, None),
            ("dispatcher@roadwatch.gov", "Liam Brooks (Road Dispatch)", UserRole.DISPATCHER, None),
            ("contractor.pave@roadwatch.gov", "Devon Grant", UserRole.CONTRACTOR, "MetroPave Civil"),
            ("contractor.asphalt@roadwatch.gov", "Nadia Lin", UserRole.CONTRACTOR, "Titan Asphalt Co."),
            ("admin@roadwatch.gov", "System Admin", UserRole.ADMIN, None),
        ]
        user_map: dict[str, User] = {}
        for email, name, role, company in users_spec:
            u = db.scalar(select(User).where(User.email == email))
            if not u:
                u = User(email=email, password_hash=pw, full_name=name, role=role, company_name=company)
                db.add(u)
                db.flush()
            user_map[email] = u

        if db.scalar(select(RoadReport.id)):
            db.commit()
            return

        samples = [
            ("RW-2026-0001", "Severe pothole on I-280 off-ramp", "Wheel-damaging asphalt cavity near merge lane.", "I-280 Cesar Chavez Ramp", "HIGHWAY", 37.7485, -122.4062, 1),
            ("RW-2026-0002", "Alligator cracking on Van Ness bus lane", "Interconnected fatigue cracks spanning 4m.", "Van Ness Ave & Eddy St", "ARTERIAL", 37.7832, -122.4214, 2),
            ("RW-2026-0003", "Utility trench subsidence on Valencia", "Sunken asphalt patch causing cyclist hazard.", "Valencia St & 18th St", "LOCAL", 37.7618, -122.4216, 3),
        ]

        created_reports: list[RoadReport] = []
        for code, title, desc, road_name, rclass, lat, lng, s in samples:
            raw = make_road_sample(damaged=True, seed=s)
            key = f"seed/{code}.jpg"
            ann_key = f"annotated/{code}.jpg"
            storage.upload_bytes(key, raw, "image/jpeg")
            det = analyze_road_frame(raw, "IMAGE", rclass)
            storage.upload_bytes(ann_key, det.annotated_jpeg, "image/jpeg")

            rep = RoadReport(
                code=code,
                title=title,
                description=desc,
                road_name=road_name,
                road_class=rclass,
                latitude=lat,
                longitude=lng,
                media_key=key,
                annotated_key=ann_key,
                media_type="IMAGE",
                defect_type=det.defect_type,
                severity_score=det.severity_score,
                confidence=det.confidence,
                detected_count=det.detected_count,
                status=ReportStatus.ANALYZED,
            )
            db.add(rep)
            db.flush()
            db.execute(
                text("UPDATE road_reports SET location = ST_SetSRID(ST_MakePoint(:lng, :lat), 4326) WHERE id = :id"),
                {"lng": lng, "lat": lat, "id": rep.id},
            )
            created_reports.append(rep)

        after_raw = make_road_sample(damaged=False, seed=99)
        after_key = "seed/RW-2026-0003-after.jpg"
        storage.upload_bytes(after_key, after_raw, "image/jpeg")
        before_raw = storage.download_bytes(created_reports[2].media_key)
        delta = compute_repair_improvement(before_raw, after_raw)

        now = datetime.now(timezone.utc)
        created_reports[2].status = ReportStatus.VERIFIED
        wo_verified = RepairWorkOrder(
            report_id=created_reports[2].id,
            contractor_id=user_map["contractor.pave@roadwatch.gov"].id,
            assigned_by_id=user_map["dispatcher@roadwatch.gov"].id,
            status=WorkOrderStatus.VERIFIED,
            instructions="Mill 5cm around sunken patch and compact hot-mix asphalt.",
            after_media_key=after_key,
            repair_notes="Hot-mix patch compacted and sealed.",
            quality_delta_score=delta,
            verified_passed=True,
            assigned_at=now - timedelta(hours=14),
            completed_at=now - timedelta(hours=4),
            verified_at=now - timedelta(hours=2),
        )
        created_reports[0].status = ReportStatus.DISPATCHED
        wo_open = RepairWorkOrder(
            report_id=created_reports[0].id,
            contractor_id=user_map["contractor.asphalt@roadwatch.gov"].id,
            assigned_by_id=user_map["dispatcher@roadwatch.gov"].id,
            status=WorkOrderStatus.ASSIGNED,
            instructions="High-priority highway ramp repair with traffic cones.",
            assigned_at=now - timedelta(hours=3),
        )
        db.add_all([wo_verified, wo_open])
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
