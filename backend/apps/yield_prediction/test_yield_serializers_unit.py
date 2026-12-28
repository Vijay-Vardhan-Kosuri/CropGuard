"""Unit tests for CropGuard yield prediction serializers."""
from apps.yield_prediction.serializers import (
    YieldPredictionInputSerializer,
    YieldPredictionSerializer,
)


def test_yield_prediction_serializers_fields():
    assert len(YieldPredictionInputSerializer.Meta.fields) > 0
    assert len(YieldPredictionSerializer.Meta.fields) > 0
