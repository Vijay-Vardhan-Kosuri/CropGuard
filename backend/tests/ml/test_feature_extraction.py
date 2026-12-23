import pytest
from ml_pipeline.preprocessing.image_processor import extract_image_features, preprocess_image


@pytest.mark.ml
def test_extract_image_features_returns_24_dims(make_leaf_image_bytes):
    arr = preprocess_image(make_leaf_image_bytes(diseased=True))
    feats, diag = extract_image_features(arr)
    assert feats.shape == (24,)
    assert "lesion_ratio" in diag
    assert diag["lesion_ratio"] >= 0.0
