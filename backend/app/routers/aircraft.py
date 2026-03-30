"""
Aircraft management routes: CRUD operations for aircraft registry.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Aircraft, User, UserRole
from app.schemas import AircraftCreate, AircraftUpdate, AircraftResponse
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/aircraft", tags=["Aircraft"])


@router.get("/", response_model=list[AircraftResponse])
def list_aircraft(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Aircraft)
    if status:
        query = query.filter(Aircraft.status == status)
    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=AircraftResponse, status_code=201)
def create_aircraft(
    aircraft_data: AircraftCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    if db.query(Aircraft).filter(Aircraft.registration_number == aircraft_data.registration_number).first():
        raise HTTPException(status_code=400, detail="Registration number already exists")

    db_aircraft = Aircraft(**aircraft_data.model_dump())
    db.add(db_aircraft)
    db.commit()
    db.refresh(db_aircraft)
    return db_aircraft


@router.get("/{aircraft_id}", response_model=AircraftResponse)
def get_aircraft(
    aircraft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    aircraft = db.query(Aircraft).filter(Aircraft.id == aircraft_id).first()
    if not aircraft:
        raise HTTPException(status_code=404, detail="Aircraft not found")
    return aircraft


@router.put("/{aircraft_id}", response_model=AircraftResponse)
def update_aircraft(
    aircraft_id: int,
    update_data: AircraftUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    aircraft = db.query(Aircraft).filter(Aircraft.id == aircraft_id).first()
    if not aircraft:
        raise HTTPException(status_code=404, detail="Aircraft not found")

    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(aircraft, field, value)

    db.commit()
    db.refresh(aircraft)
    return aircraft


@router.delete("/{aircraft_id}", status_code=204)
def delete_aircraft(
    aircraft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    aircraft = db.query(Aircraft).filter(Aircraft.id == aircraft_id).first()
    if not aircraft:
        raise HTTPException(status_code=404, detail="Aircraft not found")
    db.delete(aircraft)
    db.commit()
