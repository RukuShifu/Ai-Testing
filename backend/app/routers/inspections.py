"""
Inspection management routes: CRUD, photo upload, AI analysis trigger.
"""

import os
import uuid
import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import (
    Inspection, InspectionPhoto, InspectionStatus,
    User, UserRole, Aircraft,
)
from app.schemas import (
    InspectionCreate, InspectionUpdate, InspectionResponse,
    InspectionListResponse, InspectionPhotoResponse,
)
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/inspections", tags=["Inspections"])


@router.get("/", response_model=list[InspectionListResponse])
def list_inspections(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: str = Query(None),
    aircraft_id: int = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Inspection)

    # Technicians only see their own inspections
    if current_user.role == UserRole.TECHNICIAN.value or current_user.role == UserRole.TECHNICIAN:
        query = query.filter(Inspection.technician_id == current_user.id)

    if status:
        query = query.filter(Inspection.status == status)
    if aircraft_id:
        query = query.filter(Inspection.aircraft_id == aircraft_id)

    return query.order_by(Inspection.scheduled_date.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=InspectionResponse, status_code=201)
def create_inspection(
    data: InspectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    # Validate aircraft exists
    if not db.query(Aircraft).filter(Aircraft.id == data.aircraft_id).first():
        raise HTTPException(status_code=404, detail="Aircraft not found")
    # Validate technician exists
    tech = db.query(User).filter(User.id == data.technician_id).first()
    if not tech:
        raise HTTPException(status_code=404, detail="Technician not found")

    inspection = Inspection(**data.model_dump())
    db.add(inspection)
    db.commit()
    db.refresh(inspection)
    return inspection


@router.get("/{inspection_id}", response_model=InspectionResponse)
def get_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inspection = db.query(Inspection).filter(Inspection.id == inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    # Technicians can only see their own
    if (current_user.role == UserRole.TECHNICIAN.value or current_user.role == UserRole.TECHNICIAN) \
            and inspection.technician_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return inspection


@router.put("/{inspection_id}", response_model=InspectionResponse)
def update_inspection(
    inspection_id: int,
    update_data: InspectionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inspection = db.query(Inspection).filter(Inspection.id == inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    update_dict = update_data.model_dump(exclude_unset=True)

    # Handle status transitions
    if "status" in update_dict:
        new_status = update_dict["status"]
        if new_status == InspectionStatus.IN_PROGRESS.value:
            update_dict["started_at"] = datetime.datetime.utcnow()
        elif new_status == InspectionStatus.COMPLETED.value:
            update_dict["completed_at"] = datetime.datetime.utcnow()

    for field, value in update_dict.items():
        setattr(inspection, field, value)

    db.commit()
    db.refresh(inspection)
    return inspection


@router.post("/{inspection_id}/photos", response_model=InspectionPhotoResponse, status_code=201)
async def upload_photo(
    inspection_id: int,
    file: UploadFile = File(...),
    area_inspected: str = Form(None),
    notes: str = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inspection = db.query(Inspection).filter(Inspection.id == inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    # Validate file type
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WebP images are allowed")

    # Read and validate size
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 50MB)")

    # Save file
    upload_dir = os.path.join(settings.UPLOAD_DIR, "inspections", str(inspection_id))
    os.makedirs(upload_dir, exist_ok=True)

    ext = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
    safe_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(upload_dir, safe_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    photo = InspectionPhoto(
        inspection_id=inspection_id,
        file_path=file_path,
        file_name=file.filename or safe_filename,
        file_size=len(content),
        area_inspected=area_inspected,
        notes=notes,
    )
    db.add(photo)
    db.commit()
    db.refresh(photo)
    return photo


@router.get("/{inspection_id}/photos", response_model=list[InspectionPhotoResponse])
def list_photos(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(InspectionPhoto).filter(InspectionPhoto.inspection_id == inspection_id).all()


@router.delete("/{inspection_id}", status_code=204)
def delete_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    inspection = db.query(Inspection).filter(Inspection.id == inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")
    db.delete(inspection)
    db.commit()
