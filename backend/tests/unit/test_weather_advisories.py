import pytest
from apps.weather.services import generate_weather_advisories


@pytest.mark.unit
def test_weather_advisories_heat_and_spraying_warnings():
    advs = generate_weather_advisories(
        {"temperature_c": 39.0, "humidity_pct": 35.0, "rainfall_mm": 0.0, "rainfall_probability_pct": 10.0, "wind_speed_kmh": 25.0},
        crop_name="Tomato",
        growth_stage="flowering",
    )
    cats = {a["category"] for a in advs}
    assert "heat_stress" in cats
    assert "spraying" in cats
    assert "irrigation" in cats
