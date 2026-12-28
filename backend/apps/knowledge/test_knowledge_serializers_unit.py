"""Unit tests for CropGuard knowledge serializers."""
from apps.knowledge.views import FAQItemSerializer, KnowledgeArticleSerializer


def test_knowledge_serializers_fields():
    assert "title" in KnowledgeArticleSerializer.Meta.fields
    assert "question" in FAQItemSerializer.Meta.fields
