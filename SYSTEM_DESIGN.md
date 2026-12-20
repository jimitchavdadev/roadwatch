# System Design — RoadWatch

1. **Media Ingestion**: Client uploads pavement image/video via multipart `POST /api/v1/reports`. FastAPI stores raw bytes in MinIO (`raw/{uuid}`) and inserts a `RoadReport` with PostGIS `POINT(4326)`.
2. **CV + PyTorch Pipeline**: Celery task `analyze_report_media` decodes image or extracts the sharpest video frame via `cv2.VideoCapture`, detects dark depressed cavities and fracture edges, evaluates `PotholeSeverityNet` tensor logits, computes road-class-weighted severity, and uploads annotated bounding-box JPEG to MinIO (`annotated/{id}.jpg`).
3. **Spatial Heatmap**: `ST_SnapToGrid(location, 0.004)` clusters defects into severity-weighted cells for MapLibre GL.
4. **Before/After Verification**: Contractor uploads `after_photo`; `compute_repair_improvement` compares Canny edge roughness reduction between raw and repaired images before Inspector sign-off.
