from .models import Notification, NotificationPreference

PREF_FIELD_MAP = {
    "disease_alert": "disease_alerts",
    "weather_alert": "weather_alerts",
    "crop_reminder": "crop_reminders",
    "harvest_reminder": "crop_reminders",
    "expert_review": "expert_reviews",
    "yield_alert": "yield_alerts",
    "security_alert": "security_alerts",
}


def create_notification(
    *,
    user,
    title: str,
    message: str,
    category: str = "disease_alert",
    related_resource_id: str = "",
):
    """Create an in-app notification if user preferences permit the category."""
    if user is None:
        return None
    prefs, _ = NotificationPreference.objects.get_or_create(user=user)
    pref_attr = PREF_FIELD_MAP.get(category)
    if pref_attr and not getattr(prefs, pref_attr, True):
        return None
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        category=category,
        related_resource_id=related_resource_id,
    )
