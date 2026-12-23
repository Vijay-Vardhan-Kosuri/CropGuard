import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel


class WeatherRecord(TimeStampedModel):
    """Cached and historical weather observations for farm locations."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    location_name = models.CharField(max_length=180, db_index=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    temperature_c = models.FloatField()
    humidity_pct = models.FloatField()
    rainfall_mm = models.FloatField(default=0.0)
    rainfall_probability_pct = models.FloatField(default=0.0)
    wind_speed_kmh = models.FloatField(default=0.0)
    condition = models.CharField(max_length=120, default="Clear")
    provider = models.CharField(max_length=64, default="openweathermap")
    is_live_api = models.BooleanField(default=True)
    fetched_at = models.DateTimeField(default=timezone.now, db_index=True)
    raw_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-fetched_at"]


class WeatherAlert(TimeStampedModel):
    """Crop-specific weather advisory and extreme weather alert."""

    SEVERITY_CHOICES = [
        ("low", "Low"),
        ("moderate", "Moderate"),
        ("high", "High"),
        ("extreme", "Extreme"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="weather_alerts",
    )
    location_name = models.CharField(max_length=180, db_index=True)
    alert_type = models.CharField(max_length=64)
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default="moderate")
    crop_name = models.CharField(max_length=80, blank=True, default="")
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
