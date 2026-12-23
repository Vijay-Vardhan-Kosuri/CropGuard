import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.rbac
def test_field_officer_can_submit_inspection(auth_client_for, create_user_with_role):
    farmer = create_user_with_role("f1@test.local", "farmer")
    _, field, _, _ = create_sample_farm_bundle(farmer)
    client, _ = auth_client_for("field_officer")
    res = client.post(
        "/api/v1/field-inspections/",
        {
            "field": str(field.id),
            "inspection_date": "2026-12-20",
            "crop_health_status": "good",
            "observations": "Healthy canopy",
        },
        format="json",
    )
    assert res.status_code == 201


@pytest.mark.rbac
def test_field_officer_cannot_delete_farms(auth_client_for, create_user_with_role):
    farmer = create_user_with_role("f2@test.local", "farmer")
    farm, _, _, _ = create_sample_farm_bundle(farmer)
    client, _ = auth_client_for("field_officer")
    assert client.delete(f"/api/v1/farms/{farm.id}/").status_code == 403
