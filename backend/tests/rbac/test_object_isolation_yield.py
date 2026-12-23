import pytest


@pytest.mark.rbac
@pytest.mark.security
def test_farmer_cannot_view_other_farmers_yield_prediction(auth_client_for):
    client1, _ = auth_client_for("farmer", "yf1@test.local")
    client2, _ = auth_client_for("farmer", "yf2@test.local")

    res = client1.post(
        "/api/v1/yield-prediction/predict/",
        {
            "crop_name": "Wheat",
            "area_hectares": 3.0,
            "soil_type": "loam",
            "irrigation_method": "drip",
            "rainfall_mm": 650,
            "temperature_c": 24.0,
            "humidity_pct": 60.0,
        },
        format="json",
    )
    assert res.status_code == 201
    pred_id = res.data["id"]
    assert client2.get(f"/api/v1/yield-prediction/{pred_id}/").status_code in (403, 404)
