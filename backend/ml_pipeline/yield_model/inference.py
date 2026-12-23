"""Inference service for CropGuard Crop Yield Prediction."""

import json
from pathlib import Path

import joblib
import pandas as pd
from django.conf import settings


def _artifacts_dir() -> Path:
    return Path(
        getattr(settings, "ML_ARTIFACTS_DIR", Path(__file__).resolve().parent.parent / "artifacts")
    )


def get_yield_model_metadata() -> dict | None:
    meta_path = _artifacts_dir() / "yield_metadata.json"
    if not meta_path.exists():
        return None
    return json.loads(meta_path.read_text(encoding="utf-8"))


def predict_yield(payload: dict) -> dict:
    """Execute trained regression pipeline to predict yield per hectare and total production."""
    art_dir = _artifacts_dir()
    model_path = art_dir / "yield_regressor.joblib"
    if not model_path.exists():
        return {
            "status": "model_unavailable",
            "error": "Yield prediction model artifact is not loaded. Run ML training pipeline first.",
        }

    metadata = get_yield_model_metadata() or {}
    pipe = joblib.load(model_path)

    area_ha = float(payload["area_hectares"])
    hist_yield = float(payload.get("historical_yield_kg_ha") or 3500.0)

    row = pd.DataFrame(
        [
            {
                "crop": payload["crop"],
                "soil_type": payload["soil_type"],
                "irrigation_method": payload["irrigation_method"],
                "area_hectares": area_ha,
                "rainfall_mm": float(payload["rainfall_mm"]),
                "temperature_c": float(payload["temperature_c"]),
                "humidity_pct": float(payload["humidity_pct"]),
                "nitrogen_ppm": float(payload.get("nitrogen_ppm", 80.0)),
                "phosphorus_ppm": float(payload.get("phosphorus_ppm", 40.0)),
                "potassium_ppm": float(payload.get("potassium_ppm", 60.0)),
                "fertilizer_kg_ha": float(payload.get("fertilizer_kg_ha", 120.0)),
                "soil_ph": float(payload.get("soil_ph", 6.5)),
                "historical_yield_kg_ha": hist_yield,
            }
        ]
    )

    pred_kg_ha = max(100.0, float(pipe.predict(row)[0]))
    total_production_kg = pred_kg_ha * area_ha

    # Uncertainty interval (+/- 8% baseline or model RMSE band)
    rmse = float(metadata.get("metrics", {}).get("rmse", pred_kg_ha * 0.08))
    band = min(pred_kg_ha * 0.25, max(pred_kg_ha * 0.06, rmse))
    lower_kg_ha = max(50.0, pred_kg_ha - band)
    upper_kg_ha = pred_kg_ha + band

    # Extract top influencing features if regressor exposes feature_importances_
    reg = pipe.named_steps.get("reg")
    prep = pipe.named_steps.get("prep")
    influencing_factors = []
    if hasattr(reg, "feature_importances_") and hasattr(prep, "get_feature_names_out"):
        names = prep.get_feature_names_out()
        importances = reg.feature_importances_
        top_idx = importances.argsort()[::-1][:5]
        for idx in top_idx:
            influencing_factors.append(
                {
                    "feature": str(names[idx]).split("__")[-1],
                    "importance": round(float(importances[idx]), 4),
                }
            )

    delta_vs_hist_pct = ((pred_kg_ha - hist_yield) / hist_yield) * 100.0 if hist_yield > 0 else 0.0

    return {
        "status": "completed",
        "predicted_yield_kg_per_hectare": round(pred_kg_ha, 2),
        "expected_total_production_kg": round(total_production_kg, 2),
        "uncertainty_range_kg_per_hectare": [round(lower_kg_ha, 2), round(upper_kg_ha, 2)],
        "historical_yield_kg_per_hectare": round(hist_yield, 2),
        "historical_comparison_pct": round(delta_vs_hist_pct, 2),
        "influencing_factors": influencing_factors,
        "model_name": metadata.get("model_name", "CropGuard-Yield"),
        "model_version": metadata.get("model_version", "1.0.0"),
        "metrics": metadata.get("metrics", {}),
        "disclaimer": metadata.get(
            "known_limitations",
            "Predictions are statistical estimates and depend on input data accuracy.",
        ),
    }
