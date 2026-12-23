import pytest


@pytest.mark.api
def test_faqs_endpoint_returns_list(auth_client_for):
    from apps.knowledge.models import FAQItem

    FAQItem.objects.create(question="Q1?", answer="A1.")
    client, _ = auth_client_for("farmer")
    res = client.get("/api/v1/knowledge/faqs/")
    assert res.status_code == 200
    assert res.data["count"] == 1
