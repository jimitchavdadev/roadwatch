# RoadWatch — Road Infrastructure Intelligence Platform

![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Vue 3](https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vuedotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL%20%2B%20PostGIS-16-4169E1?logo=postgresql&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch%20%2B%20OpenCV-CV%20Detection-EE4C2C?logo=pytorch&logoColor=white)
![MinIO](https://img.shields.io/badge/MinIO-S3%20Media-C72E49?logo=minio&logoColor=white)

RoadWatch is a municipal pavement defect detection, GIS spatial clustering, and contractor repair verification platform. It combines FastAPI, SQLAlchemy 2.0 + GeoAlchemy2 (PostGIS), Alembic, MinIO S3 storage, an OpenCV + PyTorch defect detector (`PotholeSeverityNet`), and a Vue 3 + TypeScript + MapLibre GL frontend.

## Table of Contents

- [Real-World Problem & Value Proposition](#real-world-problem--value-proposition)
- [Key Capabilities](#key-capabilities)
- [Application Screenshots](#application-screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Major Workflows](#major-workflows)
- [Database & Data Model](#database--data-model)
- [API Overview](#api-overview)
- [Authentication & Security](#authentication--security)
- [Project Structure](#project-structure)
- [Local Setup & Running](#local-setup--running)
- [Automated Tests & Verification](#automated-tests--verification)
- [Limitations & Roadmap](#limitations--roadmap)
- [Documentation Index](#documentation-index)

## Real-World Problem & Value Proposition

Cities struggle to prioritize road repairs objectively and verify whether contractors actually fixed pavement defects. RoadWatch scores uploaded road photos/videos using computer vision, clusters hotspots via PostGIS `ST_SnapToGrid`, dispatches contractor work orders, and computes a before/after CV surface improvement score when repair evidence is uploaded.

## Key Capabilities

- **AI Defect Detection & Scoring**: OpenCV contour/edge analysis + PyTorch `PotholeSeverityNet` classifies defects (`POTHOLE`, `CRACK_NETWORK`, `RUTTING`, `SURFACE_SUBSIDENCE`), draws bounding boxes, and stores raw + annotated JPEGs in MinIO.
- **PostGIS GIS Heatmap**: Clusters defect coordinates via `ST_SnapToGrid(location, 0.004)` and renders prioritized defect cards with presigned MinIO URLs.
- **RBAC Work Order Lifecycle**: Inspectors/Dispatchers assign contractors; Contractors upload after-repair photos (`cv2.imdecode`-validated) for automated before/after CV improvement scoring; Inspectors verify pass or request rework with `409 Conflict` state guards.
- **Contractor Performance Scorecard**: Aggregates turnaround hours, inspection verification pass rate, and average CV surface improvement %.

## Application Screenshots

| GIS Heatmap & Prioritized Defects | Defect Upload (OpenCV + PyTorch) |
|---|---|
| ![RoadWatch Heatmap](docs/assets/screenshots/dashboard.png) | ![RoadWatch Defect Upload](docs/assets/screenshots/submit-defect.png) |

| Work Orders & Verification | Contractor Scorecard | Mobile View (`375px`) |
|---|---|---|
| ![RoadWatch Work Orders](docs/assets/screenshots/work-orders.png) | ![RoadWatch Contractors](docs/assets/screenshots/contractors-scorecard.png) | ![RoadWatch Mobile](docs/assets/screenshots/mobile-dashboard.png) |

| Screenshot | What It Demonstrates | Linked Verification |
|---|---|---|
| `docs/assets/screenshots/dashboard.png` | PostGIS heatmap and prioritized defect cards with MinIO images | `frontend/e2e/run-e2e.mjs` (desktop `1280x800`) |
| `docs/assets/screenshots/submit-defect.png` | Pavement photo/video upload form for CV/PyTorch analysis | `frontend/e2e/run-e2e.mjs` (`/submit` upload flow) |
| `docs/assets/screenshots/work-orders.png` | Authenticated inspector/contractor dispatch & before/after verification | `frontend/e2e/run-e2e.mjs` (`/login` -> `/work-orders`) |
| `docs/assets/screenshots/contractors-scorecard.png` | Contractor KPIs and CV surface improvement table | `frontend/e2e/run-e2e.mjs` (`/contractors`) |
| `docs/assets/screenshots/mobile-dashboard.png` | Responsive mobile layout with zero horizontal overflow | `frontend/e2e/run-e2e.mjs` (mobile `375x812`) |

## Technology Stack

- **Backend**: Python 3.14, FastAPI, SQLAlchemy 2.0, GeoAlchemy2, Alembic, Celery, Redis, MinIO, PyJWT, `pwdlib[argon2]`, OpenCV, PyTorch (CPU), NumPy
- **Frontend**: Vue 3, Vue Router, TypeScript, Vite, Tailwind CSS, MapLibre GL, Vitest
- **Infrastructure**: PostgreSQL 16 + PostGIS 3.4 (`15502`), Redis 7 (`16402`), MinIO (`19002`)

## System Architecture

```mermaid
flowchart LR
    User["Browser (Vue 3 + MapLibre :13102)"] -->|REST + JWT| API["FastAPI API (:14102)"]
    API --> CV["OpenCV + PyTorch Detector"]
    API --> PG["PostgreSQL + PostGIS (:15502)"]
    API --> MinIO["MinIO S3 Storage (:19002)"]
    API --> Redis["Redis / Celery (:16402)"]
```

## Major Workflows

1. **Defect Intake & Detection**: Citizen/staff uploads image/video (`POST /api/v1/reports`) -> validated (`road_class` Literal, 25 MB max, `cv2.imdecode`) -> stored in MinIO -> analyzed -> PostGIS point set.
2. **Dispatch -> Repair -> Verify**: Inspector assigns contractor (`POST /api/v1/work-orders`) -> Contractor uploads after-repair image (`POST /api/v1/work-orders/{id}/complete`) -> Inspector verifies (`POST /api/v1/work-orders/{id}/verify`).

## Database & Data Model

- `users`: `id`, `email`, `password_hash` (Argon2), `role` (`CITIZEN`, `INSPECTOR`, `DISPATCHER`, `CONTRACTOR`, `ADMIN`), `company_name`
- `road_reports`: `id`, `code`, `road_class`, `location` (`Geometry(Point, 4326)` + GIST index), `media_key`, `annotated_key`, `defect_type`, `severity_score`, `status`
- `repair_work_orders`: `id`, `report_id` (FK), `contractor_id` (FK), `status`, `after_media_key`, `quality_delta_score`, `verified_passed`

## API Overview

| Method | Endpoint | Auth / Role | Purpose |
|---|---|---|---|
| `GET` | `/api/v1/health` | Public | PostGIS, Redis, MinIO health (`503` if DB down) |
| `POST` / `GET` | `/api/v1/auth/login`, `/register`, `/me`, `/contractors` | Public / Staff | Argon2 + JWT auth and contractor listing |
| `POST` / `GET` | `/api/v1/reports`, `/reports/heatmap` | Public | Upload defect media, list reports, PostGIS heatmap |
| `POST` / `GET` | `/api/v1/work-orders`, `/{id}/complete`, `/{id}/verify` | Staff / Contractor | Assign, upload after-repair evidence, verify |
| `GET` | `/api/v1/analytics/contractors` | Public | Contractor performance & CV improvement metrics |

## Authentication & Security

- Argon2 password hashing (`pwdlib[argon2]`), PyJWT Bearer tokens, role-based guards (`require_roles`), and contractor ownership checks on `/complete`.
- 25 MB upload limit, `cv2.imdecode` validation before MinIO storage, and `Literal` road class validation.

## Project Structure

```text
roadwatch/
├── backend/
│   ├── alembic/             # Alembic migrations (0001_init.py)
│   ├── app/
│   │   ├── api/routers/     # auth.py, reports.py, work_orders.py, analytics.py
│   │   ├── core/            # config.py, database.py, security.py, storage.py
│   │   ├── models/          # entities.py
│   │   ├── services/        # detector.py (OpenCV + PyTorch)
│   │   └── workers/         # Celery app & tasks
│   └── tests/               # test_api_workflow.py, test_detector.py
├── frontend/
│   ├── e2e/run-e2e.mjs      # Playwright E2E suite
│   └── src/views/           # HeatmapView, SubmitView, WorkOrdersView, ContractorsView, LoginView
├── scripts/check-line-limits.mjs
├── docs/
├── docker-compose.yml
└── docker-compose.host.yml
```

## Local Setup & Running

```bash
cp .env.example .env
docker compose -f docker-compose.yml -f docker-compose.host.yml up -d

# Backend
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m alembic upgrade head && .venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 14102

# Frontend (new terminal)
cd frontend && npm install && npm run build && npx vite preview --port 13102 --host 127.0.0.1
```

## Automated Tests & Verification

- **Backend Pytest** (`backend/.venv/bin/python -m pytest -v tests/`): **4 passed** (`test_detector.py` + `test_api_workflow.py` including 422/400/409 validation & state guards).
- **Frontend Vitest & Build** (`cd frontend && npm test -- --run && npm run build`): **2 Vitest tests passed** + `vue-tsc && vite build` passed.
- **Line Limits** (`node scripts/check-line-limits.mjs`): **0 violations** (all source files `<= 200` lines).
- **Playwright E2E** (`node frontend/e2e/run-e2e.mjs`): **passed** across desktop, tablet, and mobile viewports with real JPEG upload, CV detection, staff sign-in, contractors scorecard, and 0 console/page errors.

## Limitations & Roadmap

- `PotholeSeverityNet` uses deterministic initialized weights paired with OpenCV morphological/edge heuristics rather than a dataset-trained checkpoint.
- Celery runs eagerly in local dev unless a separate Celery worker process is started.
- Planned: Fine-tuned pavement defect weights and rate limiting (`SlowAPI`).

## Documentation Index

- [Audit Report](docs/AUDIT_REPORT.md) · [Feature Verification Matrix](docs/FEATURE_VERIFICATION_MATRIX.md) · [Defect Register](docs/DEFECT_REGISTER.md)
- [E2E Test Report](docs/E2E_TEST_REPORT.md) · [Security Audit](docs/SECURITY_AUDIT.md) · [Final Quality Report](docs/FINAL_QUALITY_REPORT.md)
- [System Design](SYSTEM_DESIGN.md) · [API Reference](API.md) · [Database Reference](DATABASE.md)

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
