import pytest


@pytest.mark.api
def test_farm_crud_lifecycle(auth_client_for):
    client, _ = auth_client_for("farmer")
    create = client.post(
        "/api/v1/farms/",
        {
            "name": "Sahyadri Plot",
            "location_name": "Nashik",
            "region": "Maharashtra",
            "total_area": 8.5,
            "area_unit": "hectares",
        },
        format="json",
    )
    assert create.status_code == 201
    farm_id = create.data["id"]

    patch = client.patch(f"/api/v1/farms/{farm_id}/", {"total_area": 9.0}, format="json")
    assert patch.status_code == 200
    assert float(patch.data["total_area"]) == 9.0

    delete = client.delete(f"/api/v1/farms/{farm_id}/")
    assert delete.status_code == 204
    assert client.get(f"/api/v1/farms/{farm_id}/").status_code == 404
