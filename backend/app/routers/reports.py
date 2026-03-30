"""
Report management routes and AI report generation.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Report, Inspection, User, UserRole
from app.schemas import ReportCreate, ReportResponse, ReportGenerationRequest, ReportGenerationResponse
from app.auth import get_current_user, require_role
from app.ai.report_generator import generate_inspection_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/", response_model=list[ReportResponse])
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Report).order_by(Report.created_at.desc()).all()


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.post("/", response_model=ReportResponse, status_code=201)
def create_report(
    data: ReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    inspection = db.query(Inspection).filter(Inspection.id == data.inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    existing = db.query(Report).filter(Report.inspection_id == data.inspection_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Report already exists for this inspection")

    report = Report(
        **data.model_dump(),
        generated_by=current_user.id,
        ai_generated=False,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.post("/generate", response_model=ReportGenerationResponse)
async def generate_report(
    request: ReportGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
):
    """Generate an inspection report using the local LLM (Ollama)."""
    inspection = db.query(Inspection).filter(Inspection.id == request.inspection_id).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    existing = db.query(Report).filter(Report.inspection_id == request.inspection_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Report already exists for this inspection")

    try:
        result = await generate_inspection_report(db, inspection)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

    report = Report(
        inspection_id=inspection.id,
        generated_by=current_user.id,
        title=f"Inspection Report - {inspection.inspection_type} - Aircraft {inspection.aircraft_id}",
        summary=result["summary"],
        findings=result["findings"],
        recommendations=result["recommendations"],
        cost_estimate=result.get("cost_estimate"),
        repair_priority=result.get("repair_priority"),
        ai_generated=True,
        llm_model_used=result.get("model_used", "mistral"),
        full_report_text=result.get("full_text"),
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return ReportGenerationResponse(
        report_id=report.id,
        summary=report.summary or "",
        recommendations=report.recommendations or "",
        cost_estimate=report.cost_estimate,
        repair_priority=report.repair_priority or "medium",
    )
