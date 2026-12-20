# API Contract — RoadWatch

Base URL: `http://127.0.0.1:14102/api/v1` (OpenAPI docs at `/docs`)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| `GET` | `/health` | Public | Verify PostGIS, Redis, and MinIO readiness |
| `POST` | `/auth/register` | Public | Register citizen account |
| `POST` | `/auth/login` | Public | Authenticate and return JWT |
| `GET` | `/auth/contractors` | Staff | List contractors |
| `POST` | `/reports` | Public | Multipart photo/video upload + CV severity detection |
| `GET` | `/reports` | Public | List reports ordered by severity |
| `GET` | `/reports/heatmap` | Public | PostGIS `ST_SnapToGrid` defect density cells |
| `POST` | `/work-orders` | Inspector/Dispatcher/Admin | Assign repair work order |
| `GET` | `/work-orders` | Authenticated staff/contractor | List repair work orders |
| `POST` | `/work-orders/{id}/complete` | Contractor/Admin | Upload after-repair photo + compute CV delta |
| `POST` | `/work-orders/{id}/verify` | Inspector/Dispatcher/Admin | Approve or request rework |
| `GET` | `/analytics/contractors` | Public | Contractor turnaround, pass rate, and CV improvement metrics |
