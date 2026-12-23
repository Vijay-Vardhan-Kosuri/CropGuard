import pytest
from tests.factories import uploaded_image_from_bytes


@pytest.mark.rbac
@pytest.mark.security
def test_farmer_cannot_view_other_farmers_disease_scan(auth_client_for, make_leaf_image_bytes):
    client1, _ = auth_client_for("farmer", "f1@test.local")
    client2, _ = auth_client_for("farmer", "f2@test.local")

    img = uploaded_image_from_bytes(make_leaf_image_bytes())
    res = client1.post("/api/v1/disease-detection/analyze/", {"image": img, "crop_name": "Tomato"}, format="multipart")
    assert res.status_code == 201
    pred_id = res.data["prediction"]["id"]

    assert client2.get(f"/api/v1/disease-detection/{pred_id}/").status_code in (403, 404)
    assert client2.get(f"/api/v1/disease-detection/{pred_id}/report/").status_code in (403, 404)
