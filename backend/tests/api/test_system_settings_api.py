import pytest


@pytest.mark.api
def test_system_settings_crud_by_super_admin(auth_client_for):
    client, _ = auth_client_for("super_admin")
    c = client.post("/api/v1/system-settings/", {"key": "max_upload_mb", "value": {"mb": 10}}, format="json")
    assert c.status_code == 201
    sid = c.data["id"]
    u = client.patch(f"/api/v1/system-settings/{sid}/", {"value": {"mb": 15}}, format="json")
    assert u.status_code == 200
    assert u.data["value"]["mb"] == 15
