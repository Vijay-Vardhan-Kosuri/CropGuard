"""Unit tests for CropGuard farms serializers."""
from apps.farms.serializers import CropCycleSerializer, CropSerializer, CropVarietySerializer


def test_farms_serializers_fields():
    assert "name" in CropSerializer.Meta.fields
    assert "name" in CropVarietySerializer.Meta.fields
    assert "crop" in CropCycleSerializer.Meta.fields
