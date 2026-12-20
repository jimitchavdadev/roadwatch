# Development, Testing & Deployment — RoadWatch

## Local Run
```bash
docker compose -f docker-compose.yml -f docker-compose.host.yml up -d --wait
cd backend && .venv/bin/alembic upgrade head && .venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --port 14102
# Celery worker (optional when CELERY_ALWAYS_EAGER=false):
.venv/bin/celery -A app.workers.celery_app worker --loglevel=info
cd ../frontend && npm run dev
```

## Testing
```bash
cd backend && .venv/bin/pytest -v
cd frontend && npm test && npm run build && npx playwright test
```
