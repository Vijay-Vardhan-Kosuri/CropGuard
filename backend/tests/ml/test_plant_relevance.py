import pytest
from ml_pipeline.preprocessing.image_processor import assess_plant_relevance, preprocess_image


@pytest.mark.ml
def test_plant_relevance_accepts_green_leaf(make_leaf_image_bytes):
    arr = preprocess_image(make_leaf_image_bytes())
    ok, _, meta = assess_plant_relevance(arr)
    assert ok is True
    assert meta["vegetation_score"] >= 0.06


@pytest.mark.ml
def test_plant_relevance_rejects_blank_image(make_blank_image_bytes):
    arr = preprocess_image(make_blank_image_bytes())
    ok, msg, _ = assess_plant_relevance(arr)
    assert ok is False
    assert "variance" in msg.lower()
