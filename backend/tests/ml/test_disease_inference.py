import pytest
from ml_pipeline.disease_model.inference import predict_disease


@pytest.mark.ml
def test_disease_inference_returns_confidence_and_top_predictions(make_leaf_image_bytes):
    res = predict_disease(make_leaf_image_bytes(diseased=True), crop_name="Tomato")
    assert res["status"] in ("completed", "uncertain")
    assert 0.0 <= res["confidence"] <= 1.0
    assert len(res["top_predictions"]) >= 1
    assert "disclaimer" in res
