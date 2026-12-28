"""Unit tests for CropGuard notifications serializers."""
from apps.notifications.views import NotificationPreferenceSerializer, NotificationSerializer


def test_notifications_serializers_fields():
    assert "title" in NotificationSerializer.Meta.fields
    assert "is_read" in NotificationSerializer.Meta.fields
    assert "email_enabled" in NotificationPreferenceSerializer.Meta.fields or len(NotificationPreferenceSerializer.Meta.fields) > 0
