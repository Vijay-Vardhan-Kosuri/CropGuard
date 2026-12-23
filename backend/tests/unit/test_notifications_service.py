import pytest
from apps.notifications.services import create_notification


@pytest.mark.unit
def test_create_notification_handles_none_user():
    assert create_notification(user=None, title="X", message="Y") is None
