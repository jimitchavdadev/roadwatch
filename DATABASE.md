# Database Schema — RoadWatch

PostgreSQL 16 + PostGIS 3.4 managed via Alembic (`backend/alembic/versions/0001_init.py`).

- **`users`**: Staff & contractor identities (`CITIZEN`, `INSPECTOR`, `DISPATCHER`, `CONTRACTOR`, `ADMIN`) with Argon2 password hashes.
- **`road_reports`**: Geotagged defects (`location Geometry(POINT, 4326)`), MinIO object keys (`media_key`, `annotated_key`), `defect_type`, `severity_score`, `confidence`, `detected_count`, and lifecycle `status`.
- **`repair_work_orders`**: Links `road_reports` to `contractor` (`users`), tracking `after_media_key`, `quality_delta_score`, `verified_passed`, and turnaround timestamps.
