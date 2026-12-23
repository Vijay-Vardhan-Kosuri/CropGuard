import pytest


@pytest.mark.integration
def test_weather_and_farm_integration_workflow(auth_client_for):
    client, _ = auth_client_for("farmer", "wf_int@test.local")
    farm = client.post(
        "/api/v1/farms/",
        {"name": "Weather Farm", "location_name": "Nashik,IN", "region": "MH", "total_area": 3.0},
        format="json",
    )
    assert farm.status_code == 201
    w = client.get("/api/v1/weather/current/?location=Nashik,IN&crop=Tomato")
    assert w.status_code == 200
    assert len(w.data["advisories"]) >= 1
