import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.api
def test_farm_owner_cannot_add_invalid_negative_area(auth_client_for):
    client, _ = auth_client_for("farmer")
    res = client.post(
        "/api/v1/farms/",
        {"name": "Neg", "location_name": "Pune", "region": "MH", "total_area": -5},
        format="json",
    )
    assert res.status_code == 400
