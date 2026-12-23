import pytest
from ml_pipeline.disease_model.inference import predict_disease
from ml_pipeline.yield_model.inference import predict_yield


@pytest.mark.ml
def test_missing_model_artifacts_return_unavailable_gracefully(settings, tmp_path, make_leaf_image_bytes):
    settings.ML_ARTIFACTS_DIR = tmp_path
    d_res = predict_disease(make_leaf_image_bytes(), crop_name="Tomato")
    assert d_res["status"] == "model_unavailable"

    y_res = predict_yield(
        {
            "crop": "Wheat",
            "area_hectares": 2.0,
            "soil_type": "loam",
            "irrigation_method": "drip",
            "rainfall_mm": 600,
            "temperature_c": 24,
            "humidity_pct": 60,
        }
    )
    assert y_res["status"] == "model_unavailable"
