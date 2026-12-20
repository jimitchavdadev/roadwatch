# Development and Setup — RoadWatch: Road Infrastructure Intelligence (U02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Environment Variables (`.env.example`)
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `DATABASE_URL`
- `REDIS_URL`
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`
- `MINIO_ENDPOINT`
- `MINIO_ACCESS_KEY`
- `MINIO_SECRET_KEY`
- `MINIO_BUCKET`
- `MINIO_SECURE`
- `API_PORT`
- `JWT_SECRET`
- `CORS_ORIGINS`
- `VITE_API_URL`

## 2. Setup Instructions (from `README.md`)
# RoadWatch: Road Infrastructure Intelligence

RoadWatch identifies, scores, prioritizes, and verifies road defects (potholes, fatigue cracks, rutting, surface subsidence) using computer vision, PostGIS spatial clustering, S3-compatible media storage, and contractor repair verification.

## Capabilities
- **Photo & Video Defect Intake**: Upload road images or dashcam video frames stored in MinIO S3 object storage.
- **OpenCV + PyTorch Severity Scoring**: Celery worker (`analyze_report_media`) runs contour/edge/dark-cavity detection + `PotholeSeverityNet` CNN feature scoring to classify defect type, compute severity (0–100) weighted by road class (`HIGHWAY`, `ARTERIAL`, `LOCAL`), and generate bounding-box annotated imagery.
- **PostGIS GIS Heatmaps**: `GET /api/v1/reports/heatmap` aggregates `Point(4326)` detections via `ST_SnapToGrid` for live MapLibre GL visualization.
- **Repair Work Orders & Before/After Verification**: Dispatchers assign contractors; contractors upload after-repair photos scored automatically via CV edge-reduction delta (`compute_repair_improvement`), followed by Inspector pass/rework verification.
- **Contractor Performance Analytics**: Tracks turnaround hours, verification pass rate, and average CV surface improvement score.

## Quick Start

```bash
cp .env.example .env
cp .env.example backend/.env
docker compose -f docker-compose.yml -f docker-compose.host.yml up -d --wait
cd backend && .venv/bin/alembic upgrade head && .venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 14102
# In a second terminal:
cd frontend && npm run dev
```

