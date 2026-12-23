"""Training & evaluation pipeline for CropGuard Yield Prediction regression models."""

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml_pipeline.datasets.disease_taxonomy import SUPPORTED_CROPS
from ml_pipeline.datasets.generators import generate_yield_dataset

DEFAULT_ARTIFACTS_DIR = Path(__file__).resolve().parent.parent / "artifacts"

CATEGORICAL_FEATURES = ["crop", "soil_type", "irrigation_method"]
NUMERIC_FEATURES = [
    "area_hectares",
    "rainfall_mm",
    "temperature_c",
    "humidity_pct",
    "nitrogen_ppm",
    "phosphorus_ppm",
    "potassium_ppm",
    "fertilizer_kg_ha",
    "soil_ph",
    "historical_yield_kg_ha",
]


def train_yield_model(artifacts_dir: Path | None = None, version: str = "1.0.0") -> dict:
    """Train LinearRegression, RandomForestRegressor, and GradientBoostingRegressor and save best."""
    out_dir = Path(artifacts_dir or DEFAULT_ARTIFACTS_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = generate_yield_dataset(n_samples=2400, seed=42)
    X = df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y = df["yield_kg_ha"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
            ("num", StandardScaler(), NUMERIC_FEATURES),
        ]
    )

    candidates = {
        "LinearRegression": LinearRegression(),
        "RandomForestRegressor": RandomForestRegressor(
            n_estimators=120, max_depth=16, random_state=42, n_jobs=-1
        ),
        "GradientBoostingRegressor": GradientBoostingRegressor(
            n_estimators=140, max_depth=5, random_state=42
        ),
    }

    eval_results = {}
    best_name = None
    best_pipeline = None
    best_r2 = -float("inf")

    for name, reg in candidates.items():
        pipe = Pipeline([("prep", preprocessor), ("reg", reg)])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        mae = float(mean_absolute_error(y_test, preds))
        mse = float(mean_squared_error(y_test, preds))
        rmse = float(np.sqrt(mse))
        r2 = float(r2_score(y_test, preds))
        eval_results[name] = {
            "mae": round(mae, 2),
            "mse": round(mse, 2),
            "rmse": round(rmse, 2),
            "r2": round(r2, 4),
        }
        if r2 > best_r2:
            best_r2 = r2
            best_name = name
            best_pipeline = pipe

    model_path = out_dir / "yield_regressor.joblib"
    joblib.dump(best_pipeline, model_path)

    metadata = {
        "model_name": f"CropGuard-Yield-{best_name}",
        "model_version": version,
        "selected_algorithm": best_name,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "supported_crops": SUPPORTED_CROPS,
        "features": CATEGORICAL_FEATURES + NUMERIC_FEATURES,
        "metrics": eval_results[best_name],
        "all_candidate_metrics": eval_results,
        "known_limitations": (
            "Yield predictions are statistical estimates based on provided soil, weather, and "
            "historical parameters. Extreme weather shocks, pest outbreaks, and local microclimates "
            "may cause actual yields to deviate."
        ),
    }
    (out_dir / "yield_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata
