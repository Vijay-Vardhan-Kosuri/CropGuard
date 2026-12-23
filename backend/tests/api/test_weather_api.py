import pytest


@pytest.mark.api
def test_weather_current_forecast_and_alerts(auth_client_for):
    client, _ = auth_client_for("farmer")
    cur = client.get("/api/v1/weather/current/?location=Pune,IN&crop=Tomato")
    assert cur.status_code == 200
    assert "weather" in cur.data
    assert "advisories" in cur.data
    assert len(cur.data["advisories"]) >= 1

    fc = client.get("/api/v1/weather/forecast/?location=Pune,IN&days=5")
    assert fc.status_code == 200
    assert len(fc.data["forecast"]) == 5

    alerts = client.get("/api/v1/weather/alerts/?location=Pune,IN&crop=Tomato")
    assert alerts.status_code == 200
