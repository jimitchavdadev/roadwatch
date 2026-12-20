# System Architecture — RoadWatch: Road Infrastructure Intelligence (U02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Architectural Style
RoadWatch: Road Infrastructure Intelligence follows a decoupled client-server architecture with a dedicated API backend, persistent datastore(s), and an interactive frontend client.

## 2. High-Level Architecture Diagram
```mermaid
flowchart LR
    User["User / Operator"] --> UI["Frontend Client (@playwright/test, @tailwindcss/vite, @vitejs/plugin-vue)"]
    UI -->|HTTP / JSON| API["Backend Service (--extra-index-url https://download.pytorch.org/whl/cpu, PyJWT, alembic)"]
    API --> DB["Data Store (cgr.dev/chainguard/minio:latest, postgis/postgis:16-3.4-alpine, redis:7-alpine)"]
```

## 3. Component Responsibilities
- **Frontend:** Located in `frontend/src/App.vue`, handles user workflows, forms, and live API state rendering.
- **Backend API:** Exposes REST/HTTP endpoints (9 detected) and executes domain logic.
- **Database & Infrastructure:** Provisioned via `docker-compose.yml` (cgr.dev/chainguard/minio:latest, postgis/postgis:16-3.4-alpine, redis:7-alpine).

## 4. Error Handling & Recovery
- Input validation errors return HTTP `400` / `422` JSON responses.
- Database schema initialization is idempotent on startup or migration execution.
