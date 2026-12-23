import pytest
from ml_pipeline.preprocessing.image_processor import preprocess_image


@pytest.mark.ml
def test_preprocess_image_resizes_and_normalizes(make_leaf_image_bytes):
    raw = make_leaf_image_bytes(size=(400, 300))
    arr = preprocess_image(raw)
    assert arr.shape == (224, 224, 3)
    assert 0.0 <= float(arr.min()) <= float(arr.max()) <= 1.0
