import uuid

from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Notification(TimeStampedModel):
    """In-app notification for disease, weather, crop, expert review, yield, and security alerts."""

    CATEGORY_CHOICES = [
        ("disease_alert", "Disease Detection Alert"),
        ("weather_alert", "Weather Alert"),
        ("crop_reminder", "Crop Management Reminder"),
        ("harvest_reminder", "Harvesting Reminder"),
        ("expert_review", "Expert Review Notification"),
        ("yield_alert", "Yield Prediction Alert"),
        ("security_alert", "Account & Security Notification"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    category = models.CharField(
        max_length=32, choices=CATEGORY_CHOICES, default="disease_alert", db_index=True
    )
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    related_resource_id = models.CharField(max_length=120, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "is_read"])]


class NotificationPreference(TimeStampedModel):
    """Per-user notification channel and category preferences."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preferences"
    )
    disease_alerts = models.BooleanField(default=True)
    weather_alerts = models.BooleanField(default=True)
    crop_reminders = models.BooleanField(default=True)
    expert_reviews = models.BooleanField(default=True)
    yield_alerts = models.BooleanField(default=True)
    security_alerts = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=False)
