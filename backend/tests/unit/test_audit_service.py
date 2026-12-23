import pytest
from apps.audit.models import AuditLog
from apps.audit.services import log_audit_event


@pytest.mark.unit
def test_log_audit_event_persists_entry(create_user_with_role):
    user = create_user_with_role("aud1@test.local", "farmer")
    entry = log_audit_event(
        actor=user,
        action="test.action",
        resource_type="Farm",
        resource_id="123",
        details={"k": "v"},
    )
    assert entry is not None
    assert AuditLog.objects.filter(action="test.action", actor=user).exists()
