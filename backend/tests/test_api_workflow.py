import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _make_pothole_jpeg() -> bytes:
    img = np.full((240, 320, 3), (132, 134, 136), dtype=np.uint8)
    cv2.ellipse(img, (155, 120), (48, 30), 0, 0, 360, (24, 24, 26), -1)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def _make_smooth_jpeg() -> bytes:
    img = np.full((240, 320, 3), (132, 134, 136), dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def test_health_reports_postgis_redis_minio(client: TestClient):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["dependencies"]["database"] == "up"
    assert body["dependencies"]["redis"] == "up"
    assert body["dependencies"]["minio"] == "up"


def test_full_roadwatch_intake_detect_dispatch_repair_verify(client: TestClient):
    inspector_login = client.post(
        "/api/v1/auth/login",
        json={"email": "inspector@roadwatch.gov", "password": "RoadWatch!2026"},
    )
    assert inspector_login.status_code == 200
    inspector_token = inspector_login.json()["access_token"]

    contractor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "contractor.pave@roadwatch.gov", "password": "RoadWatch!2026"},
    )
    assert contractor_login.status_code == 200
    contractor_token = contractor_login.json()["access_token"]
    contractor_id = contractor_login.json()["user"]["id"]

    # 1. Submit defect photo and verify automatic CV + PyTorch analysis
    upload = client.post(
        "/api/v1/reports",
        data={
            "title": "Deep pothole near Mission & 20th",
            "description": "Steep edge asphalt crater impacting bus lane.",
            "road_name": "Mission St & 20th St",
            "road_class": "ARTERIAL",
            "latitude": "37.7587",
            "longitude": "-122.4189",
        },
        files={"media": ("pothole.jpg", _make_pothole_jpeg(), "image/jpeg")},
    )
    assert upload.status_code == 201
    report = upload.json()
    assert report["status"] == "ANALYZED"
    assert report["severity_score"] >= 12.0
    assert report["annotated_url"] is not None

    # 2. Verify GIS heatmap endpoint includes clustered grid cells
    heatmap = client.get("/api/v1/reports/heatmap")
    assert heatmap.status_code == 200
    assert len(heatmap.json()["cells"]) >= 1

    # 3. Assign contractor work order
    assign = client.post(
        "/api/v1/work-orders",
        headers={"Authorization": f"Bearer {inspector_token}"},
        json={
            "report_id": report["id"],
            "contractor_id": contractor_id,
            "instructions": "Mill edge, apply tack coat, compact asphalt patch.",
        },
    )
    assert assign.status_code == 201
    wo = assign.json()
    assert wo["status"] == "ASSIGNED"

    # 4. Contractor submits after-repair photo
    complete = client.post(
        f"/api/v1/work-orders/{wo['id']}/complete",
        headers={"Authorization": f"Bearer {contractor_token}"},
        data={"repair_notes": "Patch compacted flush with surrounding pavement."},
        files={"after_photo": ("repaired.jpg", _make_smooth_jpeg(), "image/jpeg")},
    )
    assert complete.status_code == 200
    completed_wo = complete.json()
    assert completed_wo["status"] == "REPAIRED"
    assert completed_wo["quality_delta_score"] is not None

    # 5. Inspector verifies repair and checks contractor analytics
    verify = client.post(
        f"/api/v1/work-orders/{wo['id']}/verify",
        headers={"Authorization": f"Bearer {inspector_token}"},
        json={"approved": True, "notes": "Surface flush and edge sealed."},
    )
    assert verify.status_code == 200
    assert verify.json()["status"] == "VERIFIED"

    analytics = client.get("/api/v1/analytics/contractors")
    assert analytics.status_code == 200
    assert analytics.json()["verified_repairs"] >= 2

    # 6. Validation & state-transition guards
    bad_upload = client.post(
        "/api/v1/reports",
        data={
            "title": "Bad image upload",
            "description": "Should reject bogus road_class or corrupt image",
            "road_name": "Market St",
            "road_class": "BOGUS",
            "latitude": "37.75",
            "longitude": "-122.41",
        },
        files={"media": ("bad.jpg", b"not-an-image-" * 10, "image/jpeg")},
    )
    assert bad_upload.status_code == 422

    bad_img = client.post(
        "/api/v1/reports",
        data={
            "title": "Corrupt image upload",
            "description": "Should reject undecodable image bytes",
            "road_name": "Market St",
            "road_class": "ARTERIAL",
            "latitude": "37.75",
            "longitude": "-122.41",
        },
        files={"media": ("bad.jpg", b"not-an-image-" * 10, "image/jpeg")},
    )
    assert bad_img.status_code == 400

    reverify = client.post(
        f"/api/v1/work-orders/{wo['id']}/verify",
        headers={"Authorization": f"Bearer {inspector_token}"},
        json={"approved": True, "notes": "Already verified"},
    )
    assert reverify.status_code == 409
