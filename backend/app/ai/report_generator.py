"""
LLM-based inspection report generator using Ollama.

Generates structured inspection reports including:
- Inspection summary
- Findings
- Maintenance recommendations
- Cost estimate
- Repair priority
"""

import json
import logging
from typing import Dict, Any

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Inspection, Defect, Aircraft, InspectionPhoto

logger = logging.getLogger(__name__)

# Report generation prompt template
REPORT_PROMPT_TEMPLATE = """You are an expert aircraft maintenance engineer at ZIGMAR Sdn. Bhd., a Malaysian aircraft maintenance company.

Generate a detailed inspection report based on the following inspection data.

AIRCRAFT INFORMATION:
- Registration: {registration_number}
- Model: {aircraft_model}
- Manufacturer: {manufacturer}
- Owner: {owner}
- Total Flight Hours: {flight_hours}

INSPECTION DETAILS:
- Type: {inspection_type}
- Date: {inspection_date}
- Location: {location}
- Technician Notes: {notes}

DEFECTS FOUND ({defect_count} total):
{defects_summary}

NUMBER OF PHOTOS REVIEWED: {photo_count}

Please generate a comprehensive inspection report with the following sections:

1. SUMMARY: A brief overview of the inspection findings (2-3 paragraphs)

2. FINDINGS: Detailed list of all findings and defects discovered

3. RECOMMENDATIONS: Specific maintenance actions recommended, listed by priority

4. COST_ESTIMATE: Estimated total repair cost in Malaysian Ringgit (MYR). Provide a single number.

5. REPAIR_PRIORITY: One of: low, medium, high, critical

Format your response as JSON with these exact keys:
{{"summary": "...", "findings": "...", "recommendations": "...", "cost_estimate": number, "repair_priority": "..."}}

Respond with ONLY the JSON object, no additional text.
"""


async def generate_inspection_report(db: Session, inspection: Inspection) -> Dict[str, Any]:
    """
    Generate an AI-powered inspection report using Ollama LLM.

    Args:
        db: Database session
        inspection: Inspection ORM object

    Returns:
        Dictionary with report sections
    """
    # Gather inspection data
    aircraft = db.query(Aircraft).filter(Aircraft.id == inspection.aircraft_id).first()
    defects = db.query(Defect).filter(Defect.inspection_id == inspection.id).all()
    photos = db.query(InspectionPhoto).filter(InspectionPhoto.inspection_id == inspection.id).all()

    # Build defects summary
    if defects:
        defects_lines = []
        for d in defects:
            dtype = d.defect_type.value if hasattr(d.defect_type, 'value') else d.defect_type
            defects_lines.append(
                f"- {dtype}: confidence {d.confidence:.1%}, severity {d.severity}"
            )
        defects_summary = "\n".join(defects_lines)
    else:
        defects_summary = "No defects detected by AI analysis."

    # Fill prompt
    prompt = REPORT_PROMPT_TEMPLATE.format(
        registration_number=aircraft.registration_number if aircraft else "N/A",
        aircraft_model=aircraft.aircraft_model if aircraft else "N/A",
        manufacturer=aircraft.manufacturer if aircraft else "N/A",
        owner=aircraft.owner if aircraft else "N/A",
        flight_hours=aircraft.total_flight_hours if aircraft else "N/A",
        inspection_type=inspection.inspection_type,
        inspection_date=inspection.scheduled_date.strftime("%Y-%m-%d") if inspection.scheduled_date else "N/A",
        location=inspection.location or "N/A",
        notes=inspection.notes or "No notes provided",
        defect_count=len(defects),
        defects_summary=defects_summary,
        photo_count=len(photos),
    )

    # Call Ollama API
    response = await _call_ollama(prompt)

    # Parse response
    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        # Try to extract JSON from response text
        result = _extract_json_from_text(response)

    result["model_used"] = settings.OLLAMA_MODEL
    result["full_text"] = response
    return result


async def _call_ollama(prompt: str) -> str:
    """Call Ollama API for text generation."""
    url = f"{settings.OLLAMA_BASE_URL}/api/generate"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "num_predict": 2048,
        },
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")
        except httpx.ConnectError:
            logger.error("Cannot connect to Ollama. Is it running?")
            raise ConnectionError(
                "Cannot connect to Ollama at " + settings.OLLAMA_BASE_URL +
                ". Please ensure Ollama is running (ollama serve)."
            )
        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama API error: {e.response.status_code}")
            raise


def _extract_json_from_text(text: str) -> Dict[str, Any]:
    """Attempt to extract JSON from LLM response that may contain extra text."""
    import re
    # Look for JSON block
    json_match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    # Fallback: construct from raw text
    return {
        "summary": text[:500],
        "findings": text,
        "recommendations": "Please review the full report text for recommendations.",
        "cost_estimate": None,
        "repair_priority": "medium",
    }
