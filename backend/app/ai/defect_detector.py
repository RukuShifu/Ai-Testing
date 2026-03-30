"""
YOLOv8 aircraft defect detection module.

Detects: seat_tear, seat_stain, scratch, damage, burn
Returns bounding boxes with labels and confidence scores.
"""

import os
import time
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)

# Class mapping for the aircraft defect model
DEFECT_CLASSES = {
    0: "seat_tear",
    1: "seat_stain",
    2: "scratch",
    3: "damage",
    4: "burn",
}

# Lazy-loaded model instance
_model = None


def get_model():
    """Load YOLOv8 model (lazy singleton)."""
    global _model
    if _model is None:
        try:
            from ultralytics import YOLO
            model_path = settings.YOLO_MODEL_PATH
            if os.path.exists(model_path):
                logger.info(f"Loading custom YOLO model from {model_path}")
                _model = YOLO(model_path)
            else:
                # Fall back to pretrained YOLOv8n for initial development
                logger.warning(f"Custom model not found at {model_path}, using yolov8n.pt")
                _model = YOLO("yolov8n.pt")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
    return _model


def detect_defects(image_path: str, confidence_threshold: Optional[float] = None) -> Dict[str, Any]:
    """
    Run defect detection on a single image.

    Args:
        image_path: Path to the image file
        confidence_threshold: Minimum confidence score (0-1)

    Returns:
        Dictionary with detections list, model version, and processing time
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    threshold = confidence_threshold or settings.YOLO_CONFIDENCE_THRESHOLD
    model = get_model()

    start_time = time.time()
    results = model(image_path, conf=threshold, verbose=False)
    processing_time_ms = (time.time() - start_time) * 1000

    detections = []
    for result in results:
        boxes = result.boxes
        if boxes is None:
            continue

        for i in range(len(boxes)):
            box = boxes[i]
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())

            # Get bounding box (xyxy format) and normalize
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            img_h, img_w = result.orig_shape

            defect_type = DEFECT_CLASSES.get(cls_id, f"unknown_{cls_id}")

            detections.append({
                "defect_type": defect_type,
                "confidence": round(conf, 4),
                "bbox_x": round(x1 / img_w, 4),
                "bbox_y": round(y1 / img_h, 4),
                "bbox_width": round((x2 - x1) / img_w, 4),
                "bbox_height": round((y2 - y1) / img_h, 4),
                "severity": _estimate_severity(defect_type, conf),
            })

    return {
        "detections": detections,
        "model_version": str(model.model_name) if hasattr(model, 'model_name') else "yolov8",
        "processing_time_ms": round(processing_time_ms, 2),
    }


def _estimate_severity(defect_type: str, confidence: float) -> str:
    """Estimate defect severity based on type and detection confidence."""
    severity_map = {
        "burn": "critical",
        "damage": "high",
        "seat_tear": "high",
        "scratch": "medium",
        "seat_stain": "low",
    }
    base = severity_map.get(defect_type, "medium")

    # Upgrade severity if confidence is very high
    if confidence > 0.85 and base in ("medium", "low"):
        return "high" if base == "medium" else "medium"
    return base


def batch_detect(image_paths: List[str], confidence_threshold: Optional[float] = None) -> List[Dict[str, Any]]:
    """Run detection on multiple images."""
    return [detect_defects(path, confidence_threshold) for path in image_paths]
