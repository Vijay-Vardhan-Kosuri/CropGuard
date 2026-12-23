import pytest


@pytest.mark.api
def test_knowledge_articles_and_faqs(auth_client_for):
    expert_client, _ = auth_client_for("agricultural_expert")
    create = expert_client.post(
        "/api/v1/knowledge/articles/",
        {
            "title": "Drip Irrigation for Cotton",
            "slug": "drip-irrigation-cotton",
            "category": "cultivation_guide",
            "crop_name": "Cotton",
            "summary": "Water-saving schedule for cotton.",
            "content": "Apply drip irrigation during boll formation.",
        },
        format="json",
    )
    assert create.status_code == 201

    farmer_client, _ = auth_client_for("farmer")
    lst = farmer_client.get("/api/v1/knowledge/articles/?search=Cotton")
    assert lst.status_code == 200
    assert lst.data["count"] >= 1
