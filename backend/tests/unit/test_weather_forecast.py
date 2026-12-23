import pytest
from apps.weather.services import generate_forecast


@pytest.mark.unit
def test_generate_forecast_returns_requested_days():
    fc = generate_forecast({"temperature_c": 26.0, "humidity_pct": 65.0, "rainfall_mm": 2.0, "rainfall_probability_pct": 40.0}, days=7)
    assert len(fc) == 7
    assert all("temp_min_c" in d and "temp_max_c" in d for d in fc)
