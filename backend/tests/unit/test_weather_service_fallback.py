import pytest
from apps.weather.services import fetch_current_weather


@pytest.mark.unit
def test_weather_unconfigured_returns_explicit_stale_baseline(settings):
    settings.WEATHER_API_KEY = ""
    w = fetch_current_weather("Nagpur,IN")
    assert w["is_live_api"] is False
    assert w["is_stale"] is True
    assert w["api_status"] == "provider_unconfigured"
