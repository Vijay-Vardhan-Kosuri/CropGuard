import pytest


@pytest.mark.api
def test_mark_all_notifications_read(auth_client_for):
    from apps.notifications.services import create_notification

    client, user = auth_client_for("farmer")
    create_notification(user=user, title="N1", message="M1")
    create_notification(user=user, title="N2", message="M2")

    res = client.post("/api/v1/notifications/mark-all-read/")
    assert res.status_code == 200
    assert res.data["marked_read"] == 2
