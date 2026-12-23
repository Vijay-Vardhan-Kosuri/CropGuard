import pytest
from apps.accounts.models import LoginHistory


@pytest.mark.unit
def test_login_history_tracks_failed_attempts(create_user_with_role):
    u = create_user_with_role("lh@test.local", "farmer")
    lh = LoginHistory.objects.create(user=u, email_attempted=u.email, success=False, failure_reason="Wrong password")
    assert lh.success is False
    assert lh.email_attempted == "lh@test.local"
