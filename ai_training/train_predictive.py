"""
Predictive Maintenance Model Training Script

Standalone script to train the predictive maintenance model,
or create synthetic data for development/testing.

Usage:
  python train_predictive.py --mode generate   # Generate synthetic training data
  python train_predictive.py --mode train       # Train model from database
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

MODEL_PATH = "../backend/ai_models/predictive_model.pkl"


def generate_synthetic_data(n_aircraft=50):
    """
    Generate synthetic aircraft inspection data for model development.
    In production, replace this with real database queries.
    """
    np.random.seed(42)

    data = []
    for i in range(n_aircraft):
        total_inspections = np.random.randint(1, 30)
        total_defects = np.random.poisson(total_inspections * 0.8)
        avg_defects = total_defects / max(total_inspections, 1)
        days_since = np.random.randint(5, 400)
        flight_hours = np.random.uniform(100, 15000)
        critical_ratio = np.random.uniform(0, 0.6)
        maint_count = np.random.randint(0, 20)
        avg_interval = np.random.uniform(30, 365)

        # Target: days until next expected issue
        # More defects, more flight hours, more critical = sooner
        target = max(
            15,
            avg_interval * (1 - critical_ratio * 0.5) -
            avg_defects * 8 -
            (flight_hours / 1000) * 2 +
            np.random.normal(0, 20)
        )

        data.append({
            "total_inspections": total_inspections,
            "total_defects": total_defects,
            "avg_defects_per_inspection": avg_defects,
            "days_since_last_inspection": days_since,
            "total_flight_hours": flight_hours,
            "critical_defect_ratio": critical_ratio,
            "maintenance_jobs_count": maint_count,
            "avg_time_between_inspections": avg_interval,
            "days_until_next_issue": target,
        })

    df = pd.DataFrame(data)
    os.makedirs("../backend/ai_models", exist_ok=True)
    df.to_csv("../backend/ai_models/synthetic_training_data.csv", index=False)
    print(f"Generated {n_aircraft} synthetic aircraft records")
    print(df.describe())
    return df


def train_model(data_path=None):
    """Train predictive maintenance model."""
    if data_path:
        df = pd.read_csv(data_path)
    else:
        csv_path = "../backend/ai_models/synthetic_training_data.csv"
        if not os.path.exists(csv_path):
            print("No training data found. Generating synthetic data...")
            df = generate_synthetic_data()
        else:
            df = pd.read_csv(csv_path)

    feature_cols = [
        "total_inspections", "total_defects", "avg_defects_per_inspection",
        "days_since_last_inspection", "total_flight_hours", "critical_defect_ratio",
        "maintenance_jobs_count", "avg_time_between_inspections",
    ]

    X = df[feature_cols].values
    y: np.ndarray = np.asarray(df["days_until_next_issue"].values)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Try multiple models
    models = {
        "RandomForest": RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=42),
    }

    best_name = None
    best_score = -999
    best_model = None

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        cv_scores = cross_val_score(model, X, y, cv=5, scoring="r2")
        cv_mean = cv_scores.mean()

        print(f"\n{name}:")
        print(f"  MAE: {mae:.2f} days")
        print(f"  R²: {r2:.4f}")
        print(f"  CV R² (5-fold): {cv_mean:.4f} ± {cv_scores.std():.4f}")

        if cv_mean > best_score:
            best_score = cv_mean
            best_name = name
            best_model = model

    # Save best model
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    print(f"\n✅ Best model: {best_name} (CV R²: {best_score:.4f})")
    print(f"   Saved to: {MODEL_PATH}")

    # Feature importance
    print("\nFeature Importance:")
    assert best_model is not None
    for feat, imp in sorted(zip(feature_cols, best_model.feature_importances_), key=lambda x: x[1], reverse=True):
        print(f"  {feat}: {imp:.4f}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="ZIGMAR Predictive Maintenance Training")
    parser.add_argument("--mode", choices=["generate", "train"], default="train")
    parser.add_argument("--data", type=str, help="Path to training CSV")
    parser.add_argument("--samples", type=int, default=50, help="Number of synthetic samples")
    args = parser.parse_args()

    if args.mode == "generate":
        generate_synthetic_data(args.samples)
    elif args.mode == "train":
        train_model(args.data)
