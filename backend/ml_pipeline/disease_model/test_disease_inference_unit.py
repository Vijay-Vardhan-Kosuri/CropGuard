"""Unit tests for CropGuard disease model metadata."""
from ml_pipeline.disease_model.inference import get_disease_model_metadata


def test_disease_model_metadata_returns_dict():
    meta = get_disease_model_metadata()
    assert isinstance(meta, dict)
