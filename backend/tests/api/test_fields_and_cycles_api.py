import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.api
def test_fields_and_crop_cycles_api(auth_client_for):
    client, farmer = auth_client_for("farmer")
    farm, field, crop, cycle = create_sample_farm_bundle(farmer)

    res = client.get("/api/v1/fields/")
    assert res.status_code == 200
    assert res.data["count"] == 1

    upd = client.patch(f"/api/v1/crop-cycles/{cycle.id}/", {"growth_stage": "flowering"}, format="json")
    assert upd.status_code == 200
    assert upd.data["growth_stage"] == "flowering"
