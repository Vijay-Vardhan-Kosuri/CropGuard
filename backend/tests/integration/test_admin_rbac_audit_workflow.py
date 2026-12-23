import pytest


@pytest.mark.integration
def test_admin_rbac_assignment_creates_audit_log(auth_client_for, create_user_with_role):
    sa_client, _ = auth_client_for("super_admin")
    target = create_user_with_role("rbac_int@test.local", "farmer")
    res = sa_client.post(f"/api/v1/users/{target.id}/assign-role/", {"role_code": "data_analyst"}, format="json")
    assert res.status_code == 200
    logs = sa_client.get("/api/v1/audit-logs/?action=rbac.role_assigned")
    assert logs.status_code == 200
    assert logs.data["count"] >= 1
