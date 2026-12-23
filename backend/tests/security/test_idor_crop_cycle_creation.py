import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.api
def test_crop_cycle_cannot_be_created_on_other_users_field(auth_client_for, create_user_with_role):
    other = create_user_with_role("other_c@test.local", "farmer")
    _, other_field, crop, _ = create_sample_farm_bundle(other)
    client, _ = auth_client_for("farmer", "attacker_c@test.local")
    res = client.post(
        "/api/v1/crop-cycles/",
        {
            "field": str(other_field.id),
            "crop": str(crop.id),
            "sowing_date": "2026-12-01",
            "expected_harvest_date": "2027-03-01",
        },
        format="json",
    )
    assert res.status_code == 403
