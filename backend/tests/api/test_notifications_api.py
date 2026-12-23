import pytest
from apps.notifications.services import create_notification


@pytest.mark.api
def test_notifications_list_mark_read_and_preferences(auth_client_for):
    client, user = auth_client_for("farmer")
    n = create_notification(user=user, title="Test Alert", message="Check plot 1", category="weather_alert")

    lst = client.get("/api/v1/notifications/")
    assert lst.status_code == 200
    assert lst.data["count"] == 1

    mark = client.post(f"/api/v1/notifications/{n.id}/read/")
    assert mark.status_code == 200
    assert mark.data["is_read"] is True

    pref = client.patch("/api/v1/notifications/preferences/", {"weather_alerts": False}, format="json")
    assert pref.status_code == 200
    assert pref.data["weather_alerts"] is False

    # Should respect disabled preference
    assert create_notification(user=user, title="Suppressed", message="Hidden", category="weather_alert") is None
