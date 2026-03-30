"""
Maintenance job management routes.
"""

import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MaintenanceJob, MaintenanceStatus, User, UserRole, Aircraft
from app.schemas import MaintenanceJobCreate, MaintenanceJobUpdate, MaintenanceJobResponse
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/maintenance", tags=["Maintenance"])


@router.get("/", response_model=list[MaintenanceJobResponse])
def list_maintenance_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: str = Query(None),
    aircraft_id: int = Query(None),
    priority: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(MaintenanceJob)
    if status:
        query = query.filter(MaintenanceJob.status == status)
    if aircraft_id:
        query = query.filter(MaintenanceJob.aircraft_id == aircraft_id)
    if priority:
        query = query.filter(MaintenanceJob.priority == priority)

    # Technicians see only jobs assigned to them
    if current_user.role == UserRole.TECHNICIAN.value or current_user.role == UserRole.TECHNICIAN:
        query = query.filter(MaintenanceJob.technician_id == current_user.id)

    return query.order_by(MaintenanceJob.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=MaintenanceJobResponse, status_code=201)
def create_maintenance_job(
    data: MaintenanceJobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    if not db.query(Aircraft).filter(Aircraft.id == data.aircraft_id).first():
        raise HTTPException(status_code=404, detail="Aircraft not found")

    job = MaintenanceJob(**data.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/{job_id}", response_model=MaintenanceJobResponse)
def get_maintenance_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = db.query(MaintenanceJob).filter(MaintenanceJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Maintenance job not found")
    return job


@router.put("/{job_id}", response_model=MaintenanceJobResponse)
def update_maintenance_job(
    job_id: int,
    update_data: MaintenanceJobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = db.query(MaintenanceJob).filter(MaintenanceJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Maintenance job not found")

    update_dict = update_data.model_dump(exclude_unset=True)

    if "status" in update_dict:
        new_status = update_dict["status"]
        if new_status == MaintenanceStatus.IN_PROGRESS.value:
            update_dict["started_at"] = datetime.datetime.utcnow()
        elif new_status == MaintenanceStatus.COMPLETED.value:
            update_dict["completed_at"] = datetime.datetime.utcnow()

    for field, value in update_dict.items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return job


@router.delete("/{job_id}", status_code=204)
def delete_maintenance_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    job = db.query(MaintenanceJob).filter(MaintenanceJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Maintenance job not found")
    db.delete(job)
    db.commit()
