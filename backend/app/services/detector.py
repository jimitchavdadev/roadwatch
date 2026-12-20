from dataclasses import dataclass
import tempfile
import cv2
import numpy as np
import torch
import torch.nn as nn

from app.models.entities import DefectType


class PotholeSeverityNet(nn.Module):
    """Lightweight deterministic CNN + feature head for road defect scoring."""

    def __init__(self) -> None:
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(3, 8, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((4, 4)),
        )
        self.head = nn.Linear(8 * 4 * 4, 4)
        torch.manual_seed(42)
        for m in self.modules():
            if isinstance(m, (nn.Conv2d, nn.Linear)):
                nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        features = self.conv(x).flatten(start_dim=1)
        return self.head(features)


_NET = PotholeSeverityNet().eval()
ROAD_CLASS_WEIGHT = {"HIGHWAY": 1.25, "ARTERIAL": 1.1, "LOCAL": 0.95}


@dataclass
class DetectionOutput:
    defect_type: DefectType
    severity_score: float
    confidence: float
    detected_count: int
    annotated_jpeg: bytes


def _extract_best_frame(raw_bytes: bytes, is_video: bool) -> np.ndarray:
    if not is_video:
        arr = np.frombuffer(raw_bytes, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Unable to decode uploaded image bytes")
        return img

    with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
        tmp.write(raw_bytes)
        tmp.flush()
        cap = cv2.VideoCapture(tmp.name)
        best_frame = None
        best_edge_energy = -1.0
        idx = 0
        while cap.isOpened() and idx < 60:
            ok, frame = cap.read()
            if not ok:
                break
            if idx % 5 == 0:
                edges = cv2.Canny(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), 60, 160)
                energy = float(edges.mean())
                if energy > best_edge_energy:
                    best_edge_energy = energy
                    best_frame = frame
            idx += 1
        cap.release()
        if best_frame is None:
            raise ValueError("Unable to decode frames from uploaded video")
        return best_frame


def analyze_road_frame(
    raw_bytes: bytes,
    media_type: str = "IMAGE",
    road_class: str = "ARTERIAL",
) -> DetectionOutput:
    frame = _extract_best_frame(raw_bytes, is_video=(media_type.upper() == "VIDEO"))
    h, w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Detect dark depressed cavities and fractured edges typical of potholes/cracks
    mean_val = float(blurred.mean())
    dark_thresh = max(30, int(mean_val * 0.72))
    _, dark_mask = cv2.threshold(blurred, dark_thresh, 255, cv2.THRESH_BINARY_INV)
    edges = cv2.Canny(blurred, 55, 150)
    combined = cv2.bitwise_or(dark_mask, edges)
    kernel = np.ones((5, 5), np.uint8)
    closed = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = max(80.0, (h * w) * 0.004)
    boxes = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) >= min_area]

    annotated = frame.copy()
    defect_area = 0.0
    for x, y, bw, bh in boxes[:12]:
        defect_area += bw * bh
        cv2.rectangle(annotated, (x, y), (x + bw, y + bh), (0, 69, 255), 3)
        cv2.putText(
            annotated,
            "DEFECT",
            (x, max(18, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 69, 255),
            2,
        )

    resized = cv2.resize(frame, (128, 128)).astype(np.float32) / 255.0
    tensor = torch.from_numpy(resized).permute(2, 0, 1).unsqueeze(0)
    with torch.no_grad():
        logits = _NET(tensor).squeeze(0)
        probs = torch.softmax(logits, dim=0).numpy()

    area_ratio = min(1.0, defect_area / float(max(1, h * w)))
    edge_density = float(edges.mean() / 255.0)
    aspect_list = [bw / max(1, bh) for _, _, bw, bh in boxes]
    avg_aspect = float(np.mean(aspect_list)) if aspect_list else 1.0

    if len(boxes) == 0 and edge_density > 0.08:
        defect_type = DefectType.CRACK_NETWORK
    elif avg_aspect > 2.4:
        defect_type = DefectType.RUTTING
    elif area_ratio > 0.14:
        defect_type = DefectType.SURFACE_SUBSIDENCE
    else:
        defect_type = DefectType.POTHOLE

    weight = ROAD_CLASS_WEIGHT.get(road_class.upper(), 1.0)
    raw_score = (area_ratio * 190.0 + edge_density * 140.0 + min(len(boxes), 5) * 6.5) * weight
    severity_score = round(float(np.clip(raw_score, 12.0, 99.0)), 1)
    confidence = round(float(np.clip(0.62 + max(probs) * 0.25 + min(area_ratio, 0.2) * 0.5, 0.6, 0.98)), 2)

    ok, encoded = cv2.imencode(".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
    if not ok:
        raise ValueError("Failed to encode annotated frame")

    return DetectionOutput(
        defect_type=defect_type,
        severity_score=severity_score,
        confidence=confidence,
        detected_count=max(len(boxes), 1 if edge_density > 0.05 else 0),
        annotated_jpeg=encoded.tobytes(),
    )


def compute_repair_improvement(before_bytes: bytes, after_bytes: bytes) -> float:
    """Measure surface roughness/dark-cavity reduction between before and after photos."""
    b_arr = np.frombuffer(before_bytes, dtype=np.uint8)
    a_arr = np.frombuffer(after_bytes, dtype=np.uint8)
    b_img = cv2.imdecode(b_arr, cv2.IMREAD_GRAYSCALE)
    a_img = cv2.imdecode(a_arr, cv2.IMREAD_GRAYSCALE)
    if b_img is None or a_img is None:
        return 0.0

    b_edges = float(cv2.Canny(cv2.resize(b_img, (256, 256)), 55, 150).mean())
    a_edges = float(cv2.Canny(cv2.resize(a_img, (256, 256)), 55, 150).mean())
    if b_edges <= 0.01:
        return 50.0
    reduction = ((b_edges - a_edges) / b_edges) * 100.0
    return round(float(np.clip(reduction, -50.0, 100.0)), 1)
