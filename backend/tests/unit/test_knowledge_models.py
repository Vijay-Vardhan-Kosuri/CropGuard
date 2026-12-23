import pytest
from apps.knowledge.models import FAQItem, KnowledgeArticle


@pytest.mark.unit
def test_knowledge_article_and_faq_creation(db):
    art = KnowledgeArticle.objects.create(
        title="Wheat Rust Prevention", slug="wheat-rust-prev", category="disease_prevention",
        crop_name="Wheat", summary="Summary", content="Content"
    )
    faq = FAQItem.objects.create(question="How to upload?", answer="Drag and drop.")
    assert art.is_published is True
    assert faq.display_order == 0
