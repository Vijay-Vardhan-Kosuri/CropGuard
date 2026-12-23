import pytest
from ml_pipeline.disease_model.inference import predict_disease


@pytest.mark.ml
def test_disease_inference_flags_uncertain_when_threshold_high(make_leaf_image_bytes):
    res = predict_disease(make_leaf_image_bytes(), crop_name="Tomato", confidence_threshold=0.999)
    assert res["is_uncertain"] is True
    assert res["status"] == "uncertain"
    assert res["predicted_label"] == "Unknown / Uncertain"


@pytest.mark.ml
def test_disease_inference_flags_unsupported_blank_image(make_blank_image_bytes):
    res = predict_disease(make_blank_image_bytes(), crop_name="Tomato")
    assert res["status"] == "unsupported_image"
    assert res["is_uncertain"] is True
