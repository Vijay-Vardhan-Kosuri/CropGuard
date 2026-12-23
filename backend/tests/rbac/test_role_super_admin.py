import pytest


@pytest.mark.rbac
def test_super_admin_has_all_permissions(create_user_with_role):
    user = create_user_with_role("sa@test.local", "super_admin", is_superuser=True)
    assert user.has_perm_code("rbac.manage")
    assert user.has_perm_code("system.settings")
    assert user.has_perm_code("ml.manage")
    assert user.has_perm_code("users.manage")


@pytest.mark.rbac
def test_super_admin_can_access_admin_endpoints(auth_client_for):
    client, _ = auth_client_for("super_admin")
    assert client.get("/api/v1/users/").status_code == 200
    assert client.get("/api/v1/roles/").status_code == 200
    assert client.get("/api/v1/audit-logs/").status_code == 200
    assert client.get("/api/v1/system-settings/").status_code == 200
