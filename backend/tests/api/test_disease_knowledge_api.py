import pytest


@pytest.mark.api
def test_disease_knowledge_base_search(auth_client_for):
    expert_client, _ = auth_client_for("agricultural_expert")
    expert_client.post(
        "/api/v1/disease-knowledge/",
        {
            "disease_name": "Leaf Mold",
            "scientific_name": "Passalora fulva",
            "affected_crops": ["Tomato"],
            "symptoms": "Olive-green mold on undersides",
            "possible_causes": "Fungal spores",
            "favorable_conditions": "High humidity",
            "preventive_measures": "Ventilate greenhouse",
            "cultural_practices": "Prune lower leaves",
            "biological_controls": "Bacillus subtilis",
            "ipm_recommendations": "Resistant cultivars",
        },
        format="json",
    )
    farmer_client, _ = auth_client_for("farmer")
    res = farmer_client.get("/api/v1/disease-knowledge/?search=Leaf Mold")
    assert res.status_code == 200
    assert res.data["count"] == 1
