# Codebase Guide — RoadWatch: Road Infrastructure Intelligence (U02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **66**

```text
.dockerignore
.env
.env.example
.gitignore
API.md
CHANGELOG.md
DATABASE.md
DECISIONS.md
DEPLOYMENT.md
DEVELOPMENT.md
PROJECT_STATUS.md
README.md
ROADMAP.md
SYSTEM_DESIGN.md
TESTING.md
docker-compose.host.yml
docker-compose.yml
backend/.env
backend/Dockerfile
backend/alembic.ini
backend/requirements.txt
backend/alembic/env.py
backend/alembic/versions/0001_init.py
backend/app/main.py
backend/app/seed.py
backend/app/api/deps.py
backend/app/api/routers/analytics.py
backend/app/api/routers/auth.py
backend/app/api/routers/reports.py
backend/app/api/routers/work_orders.py
backend/app/core/config.py
backend/app/core/database.py
backend/app/core/security.py
backend/app/core/storage.py
backend/app/models/entities.py
backend/app/schemas/dto.py
backend/app/services/detector.py
backend/app/workers/celery_app.py
backend/app/workers/tasks.py
backend/tests/test_api_workflow.py
backend/tests/test_detector.py
frontend/Dockerfile
frontend/index.html
frontend/package-lock.json
frontend/package.json
frontend/playwright.config.ts
frontend/tsconfig.json
frontend/vite.config.ts
frontend/e2e/roadwatch.spec.ts
frontend/src/App.vue
frontend/src/main.ts
frontend/src/router.ts
frontend/src/style.css
frontend/src/types.ts
frontend/src/components/HeatmapMap.vue
frontend/src/components/SeverityPill.vue
frontend/src/lib/api.ts
frontend/src/lib/auth.ts
frontend/src/tests/SeverityPill.test.ts
frontend/src/views/ContractorsView.vue
frontend/src/views/HeatmapView.vue
frontend/src/views/LoginView.vue
frontend/src/views/SubmitView.vue
frontend/src/views/WorkOrdersView.vue
scripts/check-line-limits.mjs
scripts/run-e2e.sh
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/App.vue`
- **Test suites:**
- `backend/tests/test_api_workflow.py`
- `backend/tests/test_detector.py`
- `frontend/e2e/roadwatch.spec.ts`
- `frontend/src/tests/SeverityPill.test.ts`

## 3. Dependency Management
- **Backend packages:** --extra-index-url https://download.pytorch.org/whl/cpu, PyJWT, alembic, celery, email-validator, fastapi, geoalchemy2, httpx, minio, numpy, opencv-python-headless, psycopg[binary], pwdlib[argon2], pydantic-settings, pytest, pytest-asyncio, python-multipart, redis, sqlalchemy, torch, uvicorn[standard]
- **Frontend packages:** @playwright/test, @tailwindcss/vite, @vitejs/plugin-vue, @vue/test-utils, jsdom, maplibre-gl, tailwindcss, typescript, vitest, vue, vue-router, vue-tsc
