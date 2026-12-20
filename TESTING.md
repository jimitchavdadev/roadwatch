# Testing Evidence — RoadWatch

1. **CV & Detector Unit Tests (`backend/tests/test_detector.py`)**: Tests `analyze_road_frame` pothole localization + bounding-box JPEG generation and `compute_repair_improvement` positive surface score on smooth repaired asphalt.
2. **API & Workflow Integration Tests (`backend/tests/test_api_workflow.py`)**: Tests live PostGIS/Redis/MinIO health, multipart image upload -> CV analysis -> GIS heatmap clustering -> work-order assignment -> after-photo upload -> Inspector verification -> contractor scorecard.
3. **Frontend Component Tests (`frontend/src/tests/SeverityPill.test.ts`)**: Vitest unit tests for severity threshold rendering.
4. **Playwright E2E (`frontend/e2e/roadwatch.spec.ts`)**: Live Chromium verification of GIS heatmap defect rendering and contractor analytics scorecard.
