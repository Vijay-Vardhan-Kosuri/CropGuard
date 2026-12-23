import pytest
from tests.factories import uploaded_image_from_bytes


@pytest.mark.integration
def test_disease_to_recommendation_to_expert_review_workflow(auth_client_for, make_leaf_image_bytes):
    farmer_client, farmer = auth_client_for("farmer", "f_int@test.local")
    expert_client, _ = auth_client_for("agricultural_expert", "e_int@test.local")

    img = uploaded_image_from_bytes(make_leaf_image_bytes(diseased=True))
    analyze = farmer_client.post(
        "/api/v1/disease-detection/analyze/", {"image": img, "crop_name": "Tomato"}, format="multipart"
    )
    assert analyze.status_code == 201
    pred_id = analyze.data["prediction"]["id"]

    # Farmer views recommendations
    recs = farmer_client.get("/api/v1/recommendations/")
    assert recs.status_code == 200

    # Expert reviews prediction
    rev = expert_client.post(
        f"/api/v1/disease-detection/{pred_id}/expert-review/",
        {"is_ai_correct": True, "confirmed_disease_name": "Early Blight", "confirmed_severity": "moderate", "notes": "Confirmed"},
        format="json",
    )
    assert rev.status_code == 201

    # Farmer receives notification
    notifs = farmer_client.get("/api/v1/notifications/")
    assert notifs.data["count"] >= 1
