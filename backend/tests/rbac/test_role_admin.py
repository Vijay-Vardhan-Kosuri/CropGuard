import pytest


@pytest.mark.rbac
def test_admin_can_view_users_and_audit_logs(auth_client_for):
    client, _ = auth_client_for("admin")
    assert client.get("/api/v1/users/").status_code == 200
    assert client.get("/api/v1/audit-logs/").status_code == 200


@pytest.mark.rbac
def test_admin_cannot_create_system_settings(auth_client_for):
    client, _ = auth_client_for("admin")
    res = client.post("/api/v1/system-settings/", {"key": "test_k", "value": {"a": 1}}, format="json")
    assert res.status_code == 403
