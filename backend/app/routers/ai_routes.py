"""
AI detection and predictive maintenance API routes.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import InspectionPhoto, Defect, User, UserRole
from app.schemas import DetectionResponse, DetectionResult, PredictionRequest, PredictionResponse
from app.auth import get_current_user
from app.ai.defect_detector import detect_defects
from app.ai.predictive import predict, train_model

router = APIRouter(prefix="/api/ai", tags=["AI"])


@router.post("/detect/{photo_id}", response_model=DetectionResponse)
def run_detection(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Run YOLOv8 defect detection on a specific inspection photo."""
    photo = db.query(InspectionPhoto).filter(InspectionPhoto.id == photo_id).first()
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")

    try:
        result = detect_defects(photo.file_path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Photo file not found on disk")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")

    # Save detected defects to database
    for det in result["detections"]:
        defect = Defect(
            inspection_id=photo.inspection_id,
            photo_id=photo.id,
            defect_type=det["defect_type"],
            confidence=det["confidence"],
            severity=det["severity"],
            bbox_x=det["bbox_x"],
            bbox_y=det["bbox_y"],
            bbox_width=det["bbox_width"],
            bbox_height=det["bbox_height"],
            model_version=result["model_version"],
        )
        db.add(defect)

    photo.ai_processed = True
    db.commit()

    return DetectionResponse(
        photo_id=photo_id,
        detections=[DetectionResult(**{k: v for k, v in d.items() if k != "severity"}) for d in result["detections"]],
        model_version=result["model_version"],
        processing_time_ms=result["processing_time_ms"],
    )


@router.post("/predict", response_model=PredictionResponse)
def predict_maintenance(
    request: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Predict maintenance needs for a specific aircraft."""
    try:
        result = predict(db, request.aircraft_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

    return PredictionResponse(**result)


@router.post("/train-predictive")
def train_predictive_model(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrain the predictive maintenance model."""
    if current_user.role not in [UserRole.ADMIN.value, UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Admin only")

    result = train_model(db)
    return result
