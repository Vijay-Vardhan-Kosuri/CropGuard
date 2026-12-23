import logging
from datetime import timedelta

import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from .models import WeatherRecord

logger = logging.getLogger("cropguard.weather")


def fetch_current_weather(
    location: str, lat: float | None = None, lon: float | None = None
) -> dict:
    """
    Fetch current weather from OpenWeatherMap if configured, with caching,
    API failure handling, and explicit stale-data detection.
    """
    location_key = (location or "Pune,IN").strip()
    cache_key = f"weather:current:{location_key.lower()}"
    cached = cache.get(cache_key)
    if cached:
        cached["from_cache"] = True
        return cached

    api_key = getattr(settings, "WEATHER_API_KEY", "")
    ttl = int(getattr(settings, "WEATHER_CACHE_TTL_SECONDS", 1800))
    stale_threshold = int(getattr(settings, "WEATHER_STALE_THRESHOLD_SECONDS", 3600))

    if api_key:
        try:
            params = {"appid": api_key, "units": "metric"}
            if lat is not None and lon is not None:
                params["lat"] = lat
                params["lon"] = lon
            else:
                params["q"] = location_key
            resp = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params=params,
                timeout=6,
            )
            resp.raise_for_status()
            data = resp.json()
            rain_1h = float(data.get("rain", {}).get("1h", 0.0))
            record = WeatherRecord.objects.create(
                location_name=data.get("name") or location_key,
                temperature_c=float(data["main"]["temp"]),
                humidity_pct=float(data["main"]["humidity"]),
                rainfall_mm=rain_1h,
                rainfall_probability_pct=80.0 if rain_1h > 0 else 15.0,
                wind_speed_kmh=round(float(data.get("wind", {}).get("speed", 0.0)) * 3.6, 1),
                condition=data.get("weather", [{}])[0].get("description", "Clear").title(),
                provider="openweathermap",
                is_live_api=True,
                fetched_at=timezone.now(),
                raw_payload=data,
            )
            payload = _serialize_weather_record(record, stale_threshold, api_status="live")
            cache.set(cache_key, payload, ttl)
            return payload
        except Exception as exc:
            logger.warning("OpenWeatherMap API failed for %s: %s", location_key, exc)

    # Fallback to latest stored record in DB if available (marked stale if older than threshold)
    latest = WeatherRecord.objects.filter(
        location_name__icontains=location_key.split(",")[0]
    ).first()
    if latest:
        return _serialize_weather_record(
            latest,
            stale_threshold,
            api_status="cached_fallback" if api_key else "provider_unconfigured",
        )

    # Open-Meteo free fallback (no API key required) if coordinates available, else explicit unconfigured state
    if lat is not None and lon is not None:
        try:
            om = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
                },
                timeout=6,
            )
            om.raise_for_status()
            cur = om.json().get("current", {})
            record = WeatherRecord.objects.create(
                location_name=location_key,
                latitude=lat,
                longitude=lon,
                temperature_c=float(cur.get("temperature_2m", 26.0)),
                humidity_pct=float(cur.get("relative_humidity_2m", 60.0)),
                rainfall_mm=float(cur.get("precipitation", 0.0)),
                rainfall_probability_pct=65.0 if float(cur.get("precipitation", 0.0)) > 0 else 15.0,
                wind_speed_kmh=float(cur.get("wind_speed_10m", 10.0)),
                condition="Observed via Open-Meteo",
                provider="open-meteo",
                is_live_api=True,
                fetched_at=timezone.now(),
            )
            payload = _serialize_weather_record(
                record, stale_threshold, api_status="live_open_meteo"
            )
            cache.set(cache_key, payload, ttl)
            return payload
        except Exception as exc:
            logger.warning("Open-Meteo fallback failed: %s", exc)

    # Explicit offline/unconfigured baseline (clearly marked is_live=False, is_stale=True)
    return {
        "location_name": location_key,
        "temperature_c": 27.5,
        "humidity_pct": 62.0,
        "rainfall_mm": 0.0,
        "rainfall_probability_pct": 20.0,
        "wind_speed_kmh": 11.2,
        "condition": "Partly Cloudy (Baseline — Configure WEATHER_API_KEY for live feed)",
        "provider": "offline_baseline",
        "is_live_api": False,
        "is_stale": True,
        "api_status": "provider_unconfigured",
        "fetched_at": timezone.now().isoformat(),
        "from_cache": False,
    }


def _serialize_weather_record(
    record: WeatherRecord, stale_threshold_seconds: int, api_status: str
) -> dict:
    age_seconds = (timezone.now() - record.fetched_at).total_seconds()
    is_stale = (not record.is_live_api) or (age_seconds > stale_threshold_seconds)
    return {
        "id": str(record.id),
        "location_name": record.location_name,
        "temperature_c": record.temperature_c,
        "humidity_pct": record.humidity_pct,
        "rainfall_mm": record.rainfall_mm,
        "rainfall_probability_pct": record.rainfall_probability_pct,
        "wind_speed_kmh": record.wind_speed_kmh,
        "condition": record.condition,
        "provider": record.provider,
        "is_live_api": record.is_live_api,
        "is_stale": is_stale,
        "age_seconds": int(age_seconds),
        "api_status": api_status,
        "fetched_at": record.fetched_at.isoformat(),
        "from_cache": False,
    }


def generate_forecast(weather: dict, days: int = 5) -> list[dict]:
    """Generate structured multi-day forecast from current weather baseline."""
    base_t = float(weather.get("temperature_c", 27.0))
    base_h = float(weather.get("humidity_pct", 60.0))
    base_r = float(weather.get("rainfall_mm", 0.0))
    now = timezone.now().date()
    forecast = []
    offsets = [0.0, 1.2, -0.8, 0.5, -1.5, 1.0, -0.4]
    for i in range(days):
        dt = now + timedelta(days=i + 1)
        temp = round(base_t + offsets[i % len(offsets)], 1)
        hum = round(min(98.0, max(25.0, base_h + (i % 3 - 1) * 5.0)), 1)
        rain_prob = round(
            min(95.0, max(5.0, (weather.get("rainfall_probability_pct", 20.0) + (i * 7) % 35))), 1
        )
        forecast.append(
            {
                "date": dt.isoformat(),
                "temp_min_c": round(temp - 4.5, 1),
                "temp_max_c": round(temp + 3.5, 1),
                "humidity_pct": hum,
                "rainfall_mm": round(base_r * 0.8 if rain_prob > 50 else 0.0, 1),
                "rainfall_probability_pct": rain_prob,
                "condition": "Rain Likely"
                if rain_prob > 60
                else ("Humid" if hum > 75 else "Clear / Mild"),
            }
        )
    return forecast


def generate_weather_advisories(
    weather: dict, crop_name: str = "", growth_stage: str = "vegetative"
) -> list[dict]:
    """Generate crop- and stage-aware agronomic advisories from weather parameters."""
    temp = float(weather.get("temperature_c", 25.0))
    hum = float(weather.get("humidity_pct", 60.0))
    rain = float(weather.get("rainfall_mm", 0.0))
    rain_prob = float(weather.get("rainfall_probability_pct", 15.0))
    wind = float(weather.get("wind_speed_kmh", 10.0))

    advisories = []
    crop_label = crop_name or "General Crops"

    # Irrigation timing
    if rain >= 10.0 or rain_prob >= 70.0:
        advisories.append(
            {
                "category": "irrigation",
                "severity": "moderate",
                "title": "Delay Scheduled Irrigation",
                "message": f"Expected rainfall ({rain_prob:.0f}% probability, {rain:.1f} mm) reduces immediate irrigation need for {crop_label}.",
            }
        )
    elif temp >= 32.0 and hum < 50.0:
        advisories.append(
            {
                "category": "irrigation",
                "severity": "high",
                "title": "Irrigate Early Morning or Dusk",
                "message": f"High evapotranspiration ({temp:.1f}°C, {hum:.0f}% RH). Schedule drip/root-zone irrigation for {crop_label} ({growth_stage} stage) in early morning.",
            }
        )
    else:
        advisories.append(
            {
                "category": "irrigation",
                "severity": "low",
                "title": "Normal Irrigation Window",
                "message": f"Current moisture conditions are favorable for standard irrigation on {crop_label}.",
            }
        )

    # Spraying suitability
    if wind > 18.0 or rain_prob > 60.0:
        advisories.append(
            {
                "category": "spraying",
                "severity": "high",
                "title": "Unsuitable for Foliar Spraying",
                "message": f"Wind speed ({wind:.1f} km/h) or rain risk ({rain_prob:.0f}%) may cause drift or wash-off. Postpone foliar applications.",
            }
        )
    else:
        advisories.append(
            {
                "category": "spraying",
                "severity": "low",
                "title": "Favorable Spraying Conditions",
                "message": "Low wind and low rain risk allow targeted foliar nutrient or bio-control application.",
            }
        )

    # Heat stress / Frost / Disease humidity warnings
    if temp >= 37.0:
        advisories.append(
            {
                "category": "heat_stress",
                "severity": "extreme",
                "title": "Heat Stress Warning",
                "message": f"Temperature ({temp:.1f}°C) threatens {crop_label} during {growth_stage} stage. Apply mulching and light cooling irrigation.",
            }
        )
    if temp <= 4.0:
        advisories.append(
            {
                "category": "frost",
                "severity": "extreme",
                "title": "Frost Risk Warning",
                "message": f"Near-freezing temperature ({temp:.1f}°C). Protect sensitive {crop_label} seedlings with row covers.",
            }
        )
    if hum >= 82.0:
        advisories.append(
            {
                "category": "disease_risk",
                "severity": "high",
                "title": "High Fungal Disease Risk",
                "message": f"High relative humidity ({hum:.0f}%) favors blights, rusts, and mildew. Increase field scouting.",
            }
        )
    if growth_stage in ("maturation", "harvested") and rain_prob >= 60.0:
        advisories.append(
            {
                "category": "harvesting",
                "severity": "high",
                "title": "Harvesting Rain Precaution",
                "message": f"High rain probability ({rain_prob:.0f}%) during {growth_stage}. Prioritize dry-window harvesting and covered grain storage.",
            }
        )

    return advisories
