"""
Pydantic schemas for request/response validation.
"""

import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


# ─── Auth Schemas ─────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


# ─── User Schemas ─────────────────────────────────────────

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., max_length=100)
    full_name: str = Field(..., min_length=1, max_length=100)
    role: str = "technician"
    phone: Optional[str] = None
    employee_id: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# ─── Aircraft Schemas ────────────────────────────────────

class AircraftBase(BaseModel):
    registration_number: str = Field(..., min_length=1, max_length=20)
    aircraft_model: str = Field(..., min_length=1, max_length=100)
    manufacturer: str = Field(..., min_length=1, max_length=100)
    year_manufactured: Optional[int] = None
    owner: str = Field(..., min_length=1, max_length=100)
    operator: Optional[str] = None
    serial_number: Optional[str] = None
    total_flight_hours: Optional[float] = 0.0
    notes: Optional[str] = None


class AircraftCreate(AircraftBase):
    pass


class AircraftUpdate(BaseModel):
    aircraft_model: Optional[str] = None
    manufacturer: Optional[str] = None
    year_manufactured: Optional[int] = None
    owner: Optional[str] = None
    operator: Optional[str] = None
    total_flight_hours: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    next_inspection_due: Optional[datetime.datetime] = None


class AircraftResponse(AircraftBase):
    id: int
    status: str
    last_inspection_date: Optional[datetime.datetime]
    next_inspection_due: Optional[datetime.datetime]
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# ─── Inspection Schemas ──────────────────────────────────

class InspectionBase(BaseModel):
    aircraft_id: int
    technician_id: int
    inspection_type: str = Field(..., max_length=50)
    scheduled_date: datetime.datetime
    location: Optional[str] = None
    notes: Optional[str] = None


class InspectionCreate(InspectionBase):
    pass


class InspectionUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    summary: Optional[str] = None
    location: Optional[str] = None
    technician_id: Optional[int] = None


class InspectionPhotoResponse(BaseModel):
    id: int
    file_name: str
    file_path: str
    area_inspected: Optional[str]
    ai_processed: bool
    uploaded_at: datetime.datetime

    class Config:
        from_attributes = True


class DefectResponse(BaseModel):
    id: int
    defect_type: str
    confidence: float
    severity: str
    description: Optional[str]
    bbox_x: Optional[float]
    bbox_y: Optional[float]
    bbox_width: Optional[float]
    bbox_height: Optional[float]
    detected_at: datetime.datetime
    photo_id: Optional[int]

    class Config:
        from_attributes = True


class InspectionResponse(InspectionBase):
    id: int
    status: str
    started_at: Optional[datetime.datetime]
    completed_at: Optional[datetime.datetime]
    summary: Optional[str]
    created_at: datetime.datetime
    photos: List[InspectionPhotoResponse] = []
    defects: List[DefectResponse] = []

    class Config:
        from_attributes = True


class InspectionListResponse(BaseModel):
    id: int
    aircraft_id: int
    technician_id: int
    inspection_type: str
    status: str
    scheduled_date: datetime.datetime
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# ─── Maintenance Schemas ─────────────────────────────────

class MaintenanceJobBase(BaseModel):
    aircraft_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: str = "medium"
    estimated_hours: Optional[float] = None
    estimated_cost: Optional[float] = None
    scheduled_date: Optional[datetime.datetime] = None


class MaintenanceJobCreate(MaintenanceJobBase):
    technician_id: Optional[int] = None
    inspection_id: Optional[int] = None


class MaintenanceJobUpdate(BaseModel):
    technician_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    actual_hours: Optional[float] = None
    actual_cost: Optional[float] = None
    scheduled_date: Optional[datetime.datetime] = None
    notes: Optional[str] = None


class MaintenanceJobResponse(MaintenanceJobBase):
    id: int
    technician_id: Optional[int]
    inspection_id: Optional[int]
    status: str
    actual_hours: Optional[float]
    actual_cost: Optional[float]
    started_at: Optional[datetime.datetime]
    completed_at: Optional[datetime.datetime]
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# ─── Report Schemas ──────────────────────────────────────

class ReportCreate(BaseModel):
    inspection_id: int
    title: str
    summary: Optional[str] = None
    findings: Optional[str] = None
    recommendations: Optional[str] = None
    cost_estimate: Optional[float] = None
    repair_priority: Optional[str] = None


class ReportResponse(BaseModel):
    id: int
    inspection_id: int
    title: str
    summary: Optional[str]
    findings: Optional[str]
    recommendations: Optional[str]
    cost_estimate: Optional[float]
    repair_priority: Optional[str]
    ai_generated: bool
    llm_model_used: Optional[str]
    full_report_text: Optional[str]
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# ─── AI Schemas ──────────────────────────────────────────

class DetectionResult(BaseModel):
    defect_type: str
    confidence: float
    bbox_x: float
    bbox_y: float
    bbox_width: float
    bbox_height: float


class DetectionResponse(BaseModel):
    photo_id: int
    detections: List[DetectionResult]
    model_version: str
    processing_time_ms: float


class ReportGenerationRequest(BaseModel):
    inspection_id: int


class ReportGenerationResponse(BaseModel):
    report_id: int
    summary: str
    recommendations: str
    cost_estimate: Optional[float]
    repair_priority: str


# ─── Dashboard Schemas ───────────────────────────────────

class DashboardStats(BaseModel):
    total_aircraft: int
    active_inspections: int
    pending_maintenance: int
    total_defects_this_month: int
    total_technicians: int
    completed_inspections_this_month: int


class DefectStats(BaseModel):
    defect_type: str
    count: int
    avg_confidence: float


# ─── Predictive Maintenance ──────────────────────────────

class PredictionRequest(BaseModel):
    aircraft_id: int


class PredictionResponse(BaseModel):
    aircraft_id: str
    predicted_next_failure_days: float
    recommended_inspection_interval_days: float
    risk_score: float
    confidence: float
    contributing_factors: List[str]
