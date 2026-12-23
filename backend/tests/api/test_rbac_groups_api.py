import pytest


@pytest.mark.api
def test_rbac_groups_crud_by_super_admin(auth_client_for):
    client, _ = auth_client_for("super_admin")
    res = client.post("/api/v1/groups/", {"name": "Western Region Agronomists", "description": "Regional team"}, format="json")
    assert res.status_code == 201
    assert client.get("/api/v1/groups/").data["count"] == 1
