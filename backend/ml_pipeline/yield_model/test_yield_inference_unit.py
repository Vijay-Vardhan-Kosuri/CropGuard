"""Unit tests for CropGuard yield model metadata."""
from ml_pipeline.yield_model.inference import get_yield_model_metadata


def test_yield_model_metadata_returns_dict():
    meta = get_yield_model_metadata()
    assert isinstance(meta, dict)
