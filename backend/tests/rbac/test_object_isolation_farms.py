import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.rbac
@pytest.mark.security
def test_farmer_cannot_access_other_farmers_farm(auth_client_for, create_user_with_role):
    other_farmer = create_user_with_role("other_farmer@test.local", "farmer")
    other_farm, _, _, _ = create_sample_farm_bundle(other_farmer, "Private Farm")

    client, _ = auth_client_for("farmer", "me@test.local")
    assert client.get(f"/api/v1/farms/{other_farm.id}/").status_code == 404
    assert client.delete(f"/api/v1/farms/{other_farm.id}/").status_code == 404
