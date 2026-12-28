"""Unit tests for CropGuard weather serializers and forecast."""
from apps.weather.services import generate_forecast
from apps.weather.views import WeatherAlertSerializer, WeatherRecordSerializer


def test_weather_serializers_and_forecast():
    assert len(WeatherRecordSerializer.Meta.fields) > 0
    assert len(WeatherAlertSerializer.Meta.fields) > 0
    forecast = generate_forecast(
        {"temperature_c": 27.0, "humidity_pct": 65.0, "rainfall_mm": 0.0, "wind_speed_kmh": 10.0},
        days=3,
    )
    assert len(forecast) == 3
