# Deployment — RoadWatch

- `backend/Dockerfile`: Multi-stage Python 3.13 slim image with CPU PyTorch, OpenCV headless, Alembic, and `/api/v1/health` probe.
- `frontend/Dockerfile`: Multi-stage Node 22 builder -> Nginx 1.27 Alpine static runtime.
- Configure `DATABASE_URL`, `REDIS_URL`, `CELERY_BROKER_URL`, `MINIO_*`, `JWT_SECRET`, and `CORS_ORIGINS` via environment secrets.
