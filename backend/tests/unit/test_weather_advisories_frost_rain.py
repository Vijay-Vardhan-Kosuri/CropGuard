import pytest
from apps.weather.services import generate_weather_advisories


@pytest.mark.unit
def test_weather_advisories_frost_and_harvest_rain():
    advs = generate_weather_advisories(
        {"temperature_c": 2.0, "humidity_pct": 88.0, "rainfall_mm": 15.0, "rainfall_probability_pct": 80.0, "wind_speed_kmh": 10.0},
        crop_name="Wheat",
        growth_stage="maturation",
    )
    cats = {a["category"] for a in advs}
    assert "frost" in cats
    assert "disease_risk" in cats
    assert "harvesting" in cats
