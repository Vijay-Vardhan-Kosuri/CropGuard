"""Unit tests for CropGuard common abstract base models."""
from apps.common.models import SoftDeleteModel, TimeStampedModel


def test_common_models_are_abstract():
    assert TimeStampedModel._meta.abstract is True
    assert SoftDeleteModel._meta.abstract is True
