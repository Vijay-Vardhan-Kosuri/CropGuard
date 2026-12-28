"""Unit tests for CropGuard disease detection serializers."""
from apps.disease_detection.serializers import (
    DiseaseCategorySerializer,
    DiseasePredictionSerializer,
    MLModelVersionSerializer,
)


def test_disease_detection_serializers_fields():
    assert "version" in MLModelVersionSerializer.Meta.fields
    assert "name" in DiseaseCategorySerializer.Meta.fields
    assert "predicted_label" in DiseasePredictionSerializer.Meta.fields
