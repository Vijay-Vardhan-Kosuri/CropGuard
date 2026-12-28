"""Unit tests for CropGuard ML pipeline registry."""
from ml_pipeline.registry import get_registry_status


def test_registry_status_returns_dict():
    status = get_registry_status()
    assert isinstance(status, dict)
