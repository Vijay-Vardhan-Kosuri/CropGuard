import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.api
def test_field_cannot_be_added_to_other_users_farm(auth_client_for, create_user_with_role):
    other = create_user_with_role("other_f@test.local", "farmer")
    other_farm, _, _, _ = create_sample_farm_bundle(other)
    client, _ = auth_client_for("farmer", "attacker_f@test.local")
    res = client.post(
        "/api/v1/fields/",
        {"farm": str(other_farm.id), "name": "Hijack Plot", "area": 1.0},
        format="json",
    )
    assert res.status_code == 403
