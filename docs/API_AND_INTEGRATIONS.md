# API and Integrations — RoadWatch: Road Infrastructure Intelligence (U02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. API Architecture
JSON-over-HTTP REST API serving the frontend application and automated test clients.

## 2. Detected Endpoints
- `GET /contractors`
- `POST /register`
- `POST /login`
- `GET /me`
- `GET /heatmap`
- `GET /{report_id}`
- `POST /{report_id}/reanalyze`
- `POST /{work_order_id}/complete`
- `POST /{work_order_id}/verify`

## 3. Validation & Error Responses
- Malformed JSON or missing required parameters return `400 Bad Request` or `422 Unprocessable Entity`.
- Missing resources return `404 Not Found`.
