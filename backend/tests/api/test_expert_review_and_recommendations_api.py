import pytest
from tests.factories import uploaded_image_from_bytes


@pytest.mark.api
def test_expert_review_and_recommendation_approval(auth_client_for, make_leaf_image_bytes):
    farmer_client, _ = auth_client_for("farmer", "f_rev@test.local")
    expert_client, _ = auth_client_for("agricultural_expert", "exp_rev@test.local")

    img = uploaded_image_from_bytes(make_leaf_image_bytes(diseased=True))
    analyze = farmer_client.post(
        "/api/v1/disease-detection/analyze/",
        {"image": img, "crop_name": "Tomato"},
        format="multipart",
    )
    pred_id = analyze.data["prediction"]["id"]
    rec_id = analyze.data["recommendation_id"]

    rev = expert_client.post(
        f"/api/v1/disease-detection/{pred_id}/expert-review/",
        {"is_ai_correct": True, "confirmed_disease_name": "Early Blight", "confirmed_severity": "moderate", "notes": "Verified"},
        format="json",
    )
    assert rev.status_code == 201

    if rec_id:
        app = expert_client.post(f"/api/v1/recommendations/{rec_id}/approve/", {"approval_notes": "Approved"}, format="json")
        assert app.status_code == 200
        assert app.data["source_type"] == "expert_verified"
        assert app.data["approval_status"] == "approved"
