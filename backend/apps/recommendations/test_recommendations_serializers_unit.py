"""Unit tests for CropGuard recommendations serializers."""
from apps.recommendations.serializers import (
    DiseaseKnowledgeBaseSerializer,
    PreventiveRecommendationSerializer,
)


def test_recommendations_serializers_fields():
    assert len(DiseaseKnowledgeBaseSerializer.Meta.fields) > 0
    assert len(PreventiveRecommendationSerializer.Meta.fields) > 0
