import pytest


@pytest.mark.rbac
def test_farmer_permissions_boundaries(auth_client_for):
    client, _ = auth_client_for("farmer")
    assert client.get("/api/v1/farms/").status_code == 200
    assert client.get("/api/v1/weather/current/").status_code == 200
    assert client.get("/api/v1/users/").status_code == 403
    assert client.get("/api/v1/audit-logs/").status_code == 403
    assert client.get("/api/v1/roles/").status_code == 403
