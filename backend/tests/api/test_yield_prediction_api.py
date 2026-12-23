import pytest


@pytest.mark.api
def test_yield_predict_and_history_api(auth_client_for):
    client, _ = auth_client_for("farmer")
    res = client.post(
        "/api/v1/yield-prediction/predict/",
        {
            "crop_name": "Rice",
            "area_hectares": 4.0,
            "soil_type": "alluvial",
            "irrigation_method": "drip",
            "rainfall_mm": 920.0,
            "temperature_c": 26.5,
            "humidity_pct": 74.0,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["predicted_yield_kg_per_hectare"] > 0

    hist = client.get("/api/v1/yield-prediction/history/")
    assert hist.status_code == 200
    assert hist.data["count"] == 1
