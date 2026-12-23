import pytest


@pytest.mark.api
def test_weather_history_endpoint(auth_client_for):
    client, _ = auth_client_for("farmer")
    res = client.get("/api/v1/weather/history/")
    assert res.status_code == 200
