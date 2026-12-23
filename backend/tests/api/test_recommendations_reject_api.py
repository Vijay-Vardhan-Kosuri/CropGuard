import pytest
from tests.factories import uploaded_image_from_bytes


@pytest.mark.api
def test_expert_can_reject_recommendation(auth_client_for, make_leaf_image_bytes):
    farmer_client, _ = auth_client_for("farmer", "f_rej@test.local")
    expert_client, _ = auth_client_for("agricultural_expert", "e_rej@test.local")

    img = uploaded_image_from_bytes(make_leaf_image_bytes(diseased=True))
    res = farmer_client.post(
        "/api/v1/disease-detection/analyze/", {"image": img, "crop_name": "Tomato"}, format="multipart"
    )
    rec_id = res.data["recommendation_id"]
    if rec_id:
        rej = expert_client.post(f"/api/v1/recommendations/{rec_id}/reject/", {"approval_notes": "Blurry image"}, format="json")
        assert rej.status_code == 200
        assert rej.data["approval_status"] == "rejected"
