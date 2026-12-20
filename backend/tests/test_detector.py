import cv2
import numpy as np
from app.models.entities import DefectType
from app.services.detector import analyze_road_frame, compute_repair_improvement


def _sample_jpeg(pothole: bool = True) -> bytes:
    img = np.full((240, 320, 3), (130, 132, 135), dtype=np.uint8)
    if pothole:
        cv2.circle(img, (160, 120), 42, (25, 25, 28), -1)
        cv2.line(img, (80, 90), (240, 150), (35, 35, 38), 3)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def test_analyze_road_frame_detects_pothole_and_returns_annotated_jpeg():
    raw = _sample_jpeg(pothole=True)
    result = analyze_road_frame(raw, media_type="IMAGE", road_class="HIGHWAY")

    assert result.defect_type in set(DefectType)
    assert result.severity_score >= 12.0
    assert result.confidence >= 0.6
    assert result.detected_count >= 1
    assert len(result.annotated_jpeg) > 500


def test_compute_repair_improvement_scores_smooth_after_photo_positively():
    before = _sample_jpeg(pothole=True)
    after = _sample_jpeg(pothole=False)
    delta = compute_repair_improvement(before, after)
    assert delta > 20.0
