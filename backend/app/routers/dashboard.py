"""
Dashboard analytics routes.
"""

import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import (
    Aircraft, Inspection, InspectionStatus, Defect,
    MaintenanceJob, MaintenanceStatus, User, UserRole,
)
from app.schemas import DashboardStats, DefectStats
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    now = datetime.datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    total_aircraft = db.query(func.count(Aircraft.id)).scalar()
    active_inspections = db.query(func.count(Inspection.id)).filter(
        Inspection.status.in_([InspectionStatus.SCHEDULED, InspectionStatus.IN_PROGRESS])
    ).scalar()
    pending_maintenance = db.query(func.count(MaintenanceJob.id)).filter(
        MaintenanceJob.status.in_([MaintenanceStatus.PENDING, MaintenanceStatus.SCHEDULED])
    ).scalar()
    defects_this_month = db.query(func.count(Defect.id)).filter(
        Defect.detected_at >= month_start
    ).scalar()
    total_technicians = db.query(func.count(User.id)).filter(
        User.role == UserRole.TECHNICIAN
    ).scalar()
    completed_this_month = db.query(func.count(Inspection.id)).filter(
        Inspection.status == InspectionStatus.COMPLETED,
        Inspection.completed_at >= month_start,
    ).scalar()

    return DashboardStats(
        total_aircraft=total_aircraft,
        active_inspections=active_inspections,
        pending_maintenance=pending_maintenance,
        total_defects_this_month=defects_this_month,
        total_technicians=total_technicians,
        completed_inspections_this_month=completed_this_month,
    )


@router.get("/defect-stats", response_model=list[DefectStats])
def get_defect_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    results = (
        db.query(
            Defect.defect_type,
            func.count(Defect.id).label("count"),
            func.avg(Defect.confidence).label("avg_confidence"),
        )
        .group_by(Defect.defect_type)
        .all()
    )
    return [
        DefectStats(
            defect_type=r.defect_type.value if hasattr(r.defect_type, 'value') else r.defect_type,
            count=r[1],
            avg_confidence=round(r.avg_confidence, 3),
        )
        for r in results
    ]


@router.get("/recent-inspections")
def get_recent_inspections(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    inspections = (
        db.query(Inspection)
        .order_by(Inspection.created_at.desc())
        .limit(10)
        .all()
    )
    return [
        {
            "id": i.id,
            "aircraft_id": i.aircraft_id,
            "status": i.status.value if hasattr(i.status, 'value') else i.status,
            "inspection_type": i.inspection_type,
            "scheduled_date": i.scheduled_date.isoformat() if i.scheduled_date else None,
            "technician_id": i.technician_id,
        }
        for i in inspections
    ]


@router.get("/maintenance-backlog")
def get_maintenance_backlog(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    jobs = (
        db.query(MaintenanceJob)
        .filter(MaintenanceJob.status.in_([MaintenanceStatus.PENDING, MaintenanceStatus.SCHEDULED]))
        .order_by(MaintenanceJob.priority.desc(), MaintenanceJob.created_at)
        .limit(20)
        .all()
    )
    return [
        {
            "id": j.id,
            "aircraft_id": j.aircraft_id,
            "title": j.title,
            "priority": j.priority.value if hasattr(j.priority, 'value') else j.priority,
            "status": j.status.value if hasattr(j.status, 'value') else j.status,
            "scheduled_date": j.scheduled_date.isoformat() if j.scheduled_date else None,
        }
        for j in jobs
    ]


@router.get("/technician-productivity")
def get_technician_productivity(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    now = datetime.datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    technicians = db.query(User).filter(User.role == UserRole.TECHNICIAN, User.is_active == True).all()
    result = []
    for tech in technicians:
        completed = db.query(func.count(Inspection.id)).filter(
            Inspection.technician_id == tech.id,
            Inspection.status == InspectionStatus.COMPLETED,
            Inspection.completed_at >= month_start,
        ).scalar()
        active = db.query(func.count(Inspection.id)).filter(
            Inspection.technician_id == tech.id,
            Inspection.status.in_([InspectionStatus.SCHEDULED, InspectionStatus.IN_PROGRESS]),
        ).scalar()
        result.append({
            "technician_id": tech.id,
            "name": tech.full_name,
            "completed_this_month": completed,
            "active_assignments": active,
        })
    return result
