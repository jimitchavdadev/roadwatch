# Security Audit — RoadWatch: Road Infrastructure Intelligence

## Verified Controls & Findings
- **Auth & RBAC**: Argon2 password hashing (`pwdlib[argon2]`), JWT (`PyJWT`), `require_roles` dependency, and contractor ownership check on `/complete`.
- **Upload Validation**: 25MB size limit + `cv2.imdecode` verification before persisting images to MinIO.
- **SQL Injection**: SQLAlchemy 2.0 parameterized queries.
- **CORS**: Configured via `settings.cors_origins`.

## Operational Note
Local development secrets in `.env` are non-production placeholders and must be replaced via a secret manager before any production deployment.
