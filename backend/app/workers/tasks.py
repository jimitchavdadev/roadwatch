from app.core.database import SessionLocal
from app.core.storage import storage
from app.models.entities import ReportStatus, RoadReport
from app.services.detector import analyze_road_frame
from app.workers.celery_app import celery_app


@celery_app.task(name="roadwatch.analyze_report_media")
def analyze_report_media(report_id: str) -> dict:
    db = SessionLocal()
    try:
        report = db.get(RoadReport, report_id)
        if not report:
            return {"status": "not_found", "report_id": report_id}

        raw_bytes = storage.download_bytes(report.media_key)
        result = analyze_road_frame(
            raw_bytes,
            media_type=report.media_type,
            road_class=report.road_class,
        )
        annotated_key = f"annotated/{report.id}.jpg"
        storage.upload_bytes(annotated_key, result.annotated_jpeg, "image/jpeg")

        report.annotated_key = annotated_key
        report.defect_type = result.defect_type
        report.severity_score = result.severity_score
        report.confidence = result.confidence
        report.detected_count = result.detected_count
        if report.status == ReportStatus.SUBMITTED:
            report.status = ReportStatus.ANALYZED

        db.commit()
        return {
            "status": "analyzed",
            "report_id": report.id,
            "severity_score": report.severity_score,
            "defect_type": report.defect_type.value,
        }
    finally:
        db.close()
