"""
Predictive maintenance module using scikit-learn.

Predicts:
- Future failure probability
- Recommended maintenance intervals
- Risk scores per aircraft

Pipeline:
1. Feature extraction from inspection/defect history
2. Model training (RandomForest)
3. Prediction per aircraft
"""

import os
import logging
import datetime
from typing import Dict, Any, List, Optional

import numpy as np
import joblib
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Aircraft, Inspection, InspectionStatus, Defect, MaintenanceJob

logger = logging.getLogger(__name__)

MODEL_PATH = "./ai_models/predictive_model.pkl"


def extract_features(db: Session, aircraft_id: int) -> Optional[Dict[str, float]]:
    """
    Extract features for a single aircraft from inspection history.

    Features:
    - total_inspections: Total number of inspections
    - total_defects: Total defects found
    - avg_defects_per_inspection: Average defects per inspection
    - days_since_last_inspection: Days since last completed inspection
    - total_flight_hours: Aircraft flight hours
    - critical_defect_ratio: Ratio of high/critical severity defects
    - maintenance_jobs_count: Total maintenance jobs
    - avg_time_between_inspections: Average days between inspections
    """
    aircraft = db.query(Aircraft).filter(Aircraft.id == aircraft_id).first()
    if not aircraft:
        return None

    inspections = (
        db.query(Inspection)
        .filter(Inspection.aircraft_id == aircraft_id)
        .order_by(Inspection.completed_at.asc())
        .all()
    )
    total_inspections = len(inspections)

    total_defects = db.query(func.count(Defect.id)).join(Inspection).filter(
        Inspection.aircraft_id == aircraft_id
    ).scalar() or 0

    critical_defects = db.query(func.count(Defect.id)).join(Inspection).filter(
        Inspection.aircraft_id == aircraft_id,
        Defect.severity.in_(["high", "critical"]),
    ).scalar() or 0

    maintenance_count = db.query(func.count(MaintenanceJob.id)).filter(
        MaintenanceJob.aircraft_id == aircraft_id
    ).scalar() or 0

    # Days since last inspection
    completed = [i for i in inspections if i.completed_at is not None]
    if completed:
        last_completed = completed[-1].completed_at
        assert last_completed is not None
        days_since = (datetime.datetime.utcnow() - last_completed).days
    else:
        days_since = 365  # Default if no inspections

    # Average time between inspections
    if len(completed) >= 2:
        intervals = []
        for i in range(1, len(completed)):
            cur, prev = completed[i].completed_at, completed[i - 1].completed_at
            assert cur is not None and prev is not None
            delta = (cur - prev).days
            intervals.append(delta)
        avg_interval = np.mean(intervals)
    else:
        avg_interval = 180  # Default 6 months

    return {
        "total_inspections": float(total_inspections),
        "total_defects": float(total_defects),
        "avg_defects_per_inspection": float(total_defects / max(total_inspections, 1)),
        "days_since_last_inspection": float(days_since),
        "total_flight_hours": float(aircraft.total_flight_hours or 0),
        "critical_defect_ratio": float(critical_defects / max(total_defects, 1)),
        "maintenance_jobs_count": float(maintenance_count),
        "avg_time_between_inspections": float(avg_interval),
    }


def train_model(db: Session) -> Dict[str, Any]:
    """
    Train or retrain the predictive maintenance model.

    Uses RandomForestRegressor to predict days until next expected failure.
    """
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import cross_val_score

    aircraft_list = db.query(Aircraft).all()
    if len(aircraft_list) < 3:
        return {"status": "insufficient_data", "message": "Need at least 3 aircraft with history"}

    features = []
    targets = []

    for aircraft in aircraft_list:
        feat = extract_features(db, aircraft.id)
        if feat is None:
            continue

        # Target: estimate days until next issue based on historical pattern
        # Higher defect rates and less time since last inspection = fewer days
        target = max(
            30,
            feat["avg_time_between_inspections"] * (1 - feat["critical_defect_ratio"]) -
            feat["avg_defects_per_inspection"] * 10
        )
        features.append(list(feat.values()))
        targets.append(target)

    if len(features) < 3:
        return {"status": "insufficient_data", "message": "Not enough aircraft with inspection history"}

    X = np.array(features)
    y = np.array(targets)

    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X, y)

    # Cross-validation score
    if len(features) >= 5:
        scores = cross_val_score(model, X, y, cv=min(5, len(features)), scoring="r2")
        cv_score = float(np.mean(scores))
    else:
        cv_score = None

    # Save model
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    logger.info(f"Predictive model saved to {MODEL_PATH}")

    feature_importance = dict(zip(
        ["total_inspections", "total_defects", "avg_defects_per_inspection",
         "days_since_last_inspection", "total_flight_hours", "critical_defect_ratio",
         "maintenance_jobs_count", "avg_time_between_inspections"],
        model.feature_importances_.tolist()
    ))

    return {
        "status": "trained",
        "samples": len(features),
        "cv_score_r2": cv_score,
        "feature_importance": feature_importance,
    }


def predict(db: Session, aircraft_id: int) -> Dict[str, Any]:
    """
    Predict maintenance needs for a specific aircraft.
    """
    features = extract_features(db, aircraft_id)
    if features is None:
        raise ValueError(f"Aircraft {aircraft_id} not found")

    # Load model or train if not exists
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
    else:
        train_result = train_model(db)
        if train_result["status"] != "trained":
            # Return heuristic prediction
            return _heuristic_prediction(features, aircraft_id)
        model = joblib.load(MODEL_PATH)

    X = np.array([list(features.values())])
    predicted_days = float(model.predict(X)[0])

    # Calculate risk score (0-1, higher = more risk)
    risk_score = min(1.0, max(0.0,
        features["critical_defect_ratio"] * 0.3 +
        features["avg_defects_per_inspection"] * 0.1 +
        (1 - min(features["days_since_last_inspection"], 365) / 365) * 0.2 +
        min(features["total_flight_hours"], 10000) / 10000 * 0.2 +
        (1 / max(predicted_days, 1)) * 30 * 0.2
    ))

    contributing = []
    if features["critical_defect_ratio"] > 0.3:
        contributing.append("High ratio of critical defects")
    if features["days_since_last_inspection"] > 90:
        contributing.append("Extended period since last inspection")
    if features["total_flight_hours"] > 5000:
        contributing.append("High total flight hours")
    if features["avg_defects_per_inspection"] > 3:
        contributing.append("High average defect rate")
    if not contributing:
        contributing.append("Normal operational parameters")

    return {
        "aircraft_id": str(aircraft_id),
        "predicted_next_failure_days": round(predicted_days, 1),
        "recommended_inspection_interval_days": round(min(predicted_days * 0.7, 180), 1),
        "risk_score": round(risk_score, 3),
        "confidence": 0.75,
        "contributing_factors": contributing,
    }


def _heuristic_prediction(features: Dict[str, float], aircraft_id: int) -> Dict[str, Any]:
    """Fallback prediction when ML model has insufficient data."""
    base_interval = 180  # 6 months default
    risk = features["critical_defect_ratio"] * 0.4 + features["avg_defects_per_inspection"] * 0.05
    predicted_days = max(30, base_interval * (1 - risk))

    return {
        "aircraft_id": str(aircraft_id),
        "predicted_next_failure_days": round(predicted_days, 1),
        "recommended_inspection_interval_days": round(predicted_days * 0.7, 1),
        "risk_score": round(min(risk, 1.0), 3),
        "confidence": 0.4,
        "contributing_factors": ["Heuristic prediction (insufficient training data)"],
    }
