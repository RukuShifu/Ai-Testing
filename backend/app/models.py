from __future__ import annotations
"""
SQLAlchemy ORM models for the ZIGMAR platform.

Database Schema:
- users: Authentication and role-based access
- aircraft: Aircraft registry
- inspections: Inspection jobs
- inspection_photos: Uploaded inspection images
- defects: AI-detected defects
- maintenance_jobs: Scheduled maintenance
- reports: Generated inspection reports
- technician_assignments: Technician to inspection mapping
"""

import datetime
import enum
from typing import Optional, List
from sqlalchemy import (
    String, Float, Text, DateTime,
    ForeignKey, Enum, JSON
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database import Base


# ─── Enums ────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    TECHNICIAN = "technician"


class InspectionStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MaintenanceStatus(str, enum.Enum):
    PENDING = "pending"
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MaintenancePriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DefectType(str, enum.Enum):
    SEAT_TEAR = "seat_tear"
    SEAT_STAIN = "seat_stain"
    SCRATCH = "scratch"
    DAMAGE = "damage"
    BURN = "burn"


# ─── Models ───────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(100))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.TECHNICIAN)
    is_active: Mapped[bool] = mapped_column(default=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    employee_id: Mapped[Optional[str]] = mapped_column(String(20), unique=True, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    inspections: Mapped[List["Inspection"]] = relationship(back_populates="assigned_technician", foreign_keys="Inspection.technician_id")
    maintenance_jobs: Mapped[List["MaintenanceJob"]] = relationship(back_populates="assigned_technician", foreign_keys="MaintenanceJob.technician_id")


class Aircraft(Base):
    __tablename__ = "aircraft"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    registration_number: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    aircraft_model: Mapped[str] = mapped_column(String(100))
    manufacturer: Mapped[str] = mapped_column(String(100))
    year_manufactured: Mapped[Optional[int]] = mapped_column(nullable=True)
    owner: Mapped[str] = mapped_column(String(100))
    operator: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    serial_number: Mapped[Optional[str]] = mapped_column(String(50), unique=True, nullable=True)
    total_flight_hours: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    last_inspection_date: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    next_inspection_due: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    inspections: Mapped[List["Inspection"]] = relationship(back_populates="aircraft")
    maintenance_jobs: Mapped[List["MaintenanceJob"]] = relationship(back_populates="aircraft")


class Inspection(Base):
    __tablename__ = "inspections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    aircraft_id: Mapped[int] = mapped_column(ForeignKey("aircraft.id"))
    technician_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    inspection_type: Mapped[str] = mapped_column(String(50))
    status: Mapped[InspectionStatus] = mapped_column(Enum(InspectionStatus), default=InspectionStatus.SCHEDULED)
    scheduled_date: Mapped[datetime.datetime] = mapped_column(DateTime)
    started_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    aircraft: Mapped["Aircraft"] = relationship(back_populates="inspections")
    assigned_technician: Mapped["User"] = relationship(back_populates="inspections", foreign_keys=[technician_id])
    photos: Mapped[List["InspectionPhoto"]] = relationship(back_populates="inspection", cascade="all, delete-orphan")
    defects: Mapped[List["Defect"]] = relationship(back_populates="inspection", cascade="all, delete-orphan")
    report: Mapped[Optional["Report"]] = relationship(back_populates="inspection", uselist=False, cascade="all, delete-orphan")


class InspectionPhoto(Base):
    __tablename__ = "inspection_photos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    inspection_id: Mapped[int] = mapped_column(ForeignKey("inspections.id"))
    file_path: Mapped[str] = mapped_column(String(500))
    file_name: Mapped[str] = mapped_column(String(255))
    file_size: Mapped[Optional[int]] = mapped_column(nullable=True)
    area_inspected: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_processed: Mapped[bool] = mapped_column(default=False)
    uploaded_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    inspection: Mapped["Inspection"] = relationship(back_populates="photos")
    defects: Mapped[List["Defect"]] = relationship(back_populates="photo", cascade="all, delete-orphan")


class Defect(Base):
    __tablename__ = "defects"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    inspection_id: Mapped[int] = mapped_column(ForeignKey("inspections.id"))
    photo_id: Mapped[Optional[int]] = mapped_column(ForeignKey("inspection_photos.id"), nullable=True)
    defect_type: Mapped[DefectType] = mapped_column(Enum(DefectType))
    confidence: Mapped[float] = mapped_column(Float)
    severity: Mapped[str] = mapped_column(String(20), default="medium")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Bounding box coordinates (normalized 0-1)
    bbox_x: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_y: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_width: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_height: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    # AI model metadata
    model_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    detected_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    inspection: Mapped["Inspection"] = relationship(back_populates="defects")
    photo: Mapped[Optional["InspectionPhoto"]] = relationship(back_populates="defects")


class MaintenanceJob(Base):
    __tablename__ = "maintenance_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    aircraft_id: Mapped[int] = mapped_column(ForeignKey("aircraft.id"))
    technician_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    inspection_id: Mapped[Optional[int]] = mapped_column(ForeignKey("inspections.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority: Mapped[MaintenancePriority] = mapped_column(Enum(MaintenancePriority), default=MaintenancePriority.MEDIUM)
    status: Mapped[MaintenanceStatus] = mapped_column(Enum(MaintenanceStatus), default=MaintenanceStatus.PENDING)
    estimated_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estimated_cost: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_cost: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    scheduled_date: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    started_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    parts_required: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    aircraft: Mapped["Aircraft"] = relationship(back_populates="maintenance_jobs")
    assigned_technician: Mapped[Optional["User"]] = relationship(back_populates="maintenance_jobs", foreign_keys=[technician_id])


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    inspection_id: Mapped[int] = mapped_column(ForeignKey("inspections.id"), unique=True)
    generated_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    findings: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cost_estimate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    repair_priority: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    ai_generated: Mapped[bool] = mapped_column(default=False)
    llm_model_used: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    full_report_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    inspection: Mapped["Inspection"] = relationship(back_populates="report")
