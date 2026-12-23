import pytest
from apps.accounts.models import UserSession


@pytest.mark.unit
def test_user_session_defaults_active(create_user_with_role):
    u = create_user_with_role("us@test.local", "farmer")
    s = UserSession.objects.create(user=u, ip_address="127.0.0.1")
    assert s.is_active is True
    assert s.revoked_at is None
