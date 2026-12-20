# Technical Decisions — RoadWatch: Road Infrastructure Intelligence (U02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## Recorded Architectural & Implementation Decisions
# Architectural Decisions — RoadWatch

- **Chainguard MinIO (`cgr.dev/chainguard/minio:latest`)**: Used because `minio/minio` on Docker Hub returned `pull access denied`; fully S3-API compatible with `minio` Python SDK.
- **CPU PyTorch + OpenCV Hybrid Detector**: Combines deterministic OpenCV contour/Canny cavity localization with `PotholeSeverityNet` CNN feature extraction so inference executes reliably in ~50ms on CPU without requiring GPU hardware or external weights downloads.
- **PostGIS `ST_SnapToGrid` Heatmap**: Aggregates defect severity directly in PostgreSQL without loading full geometry tables into application memory.

- Local Docker networking uses `docker-compose.host.yml` alongside `docker-compose.yml` on hosts where bridge `veth` creation is restricted.
