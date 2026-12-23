import pytest
from ml_pipeline.yield_model.inference import predict_yield
from ml_pipeline.yield_model.trainer import train_yield_model


@pytest.mark.ml
def test_yield_trainer_and_inference(tmp_path):
    meta = train_yield_model(artifacts_dir=tmp_path, version="test-1.0")
    assert meta["metrics"]["r2"] >= 0.85
    assert (tmp_path / "yield_regressor.joblib").exists()

    res = predict_yield(
        {
            "crop": "Rice",
            "area_hectares": 5.0,
            "soil_type": "alluvial",
            "irrigation_method": "drip",
            "rainfall_mm": 900.0,
            "temperature_c": 26.0,
            "humidity_pct": 75.0,
            "historical_yield_kg_ha": 4200.0,
        }
    )
    assert res["status"] == "completed"
    assert res["predicted_yield_kg_per_hectare"] > 0
    assert res["expected_total_production_kg"] == pytest.approx(res["predicted_yield_kg_per_hectare"] * 5.0, rel=1e-2)
