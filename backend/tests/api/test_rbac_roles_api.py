import pytest


@pytest.mark.api
def test_rbac_roles_and_permissions_endpoints(auth_client_for):
    client, _ = auth_client_for("super_admin", is_superuser=True) if False else auth_client_for("admin")
    roles = client.get("/api/v1/roles/")
    assert roles.status_code == 200
    assert roles.data["count"] == 8

    perms = client.get("/api/v1/permissions/")
    assert perms.status_code == 200
    assert perms.data["count"] >= 25
