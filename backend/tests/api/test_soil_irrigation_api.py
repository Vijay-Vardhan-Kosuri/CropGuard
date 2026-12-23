import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.api
def test_soil_and_irrigation_records_api(auth_client_for):
    client, farmer = auth_client_for("farmer")
    _, field, _, _ = create_sample_farm_bundle(farmer)

    soil = client.post(
        "/api/v1/soil-records/",
        {"field": str(field.id), "recorded_date": "2026-12-15", "ph": 6.8, "nitrogen_ppm": 120},
        format="json",
    )
    assert soil.status_code == 201

    irrig = client.post(
        "/api/v1/irrigation-records/",
        {"field": str(field.id), "irrigation_date": "2026-12-16", "method": "drip", "duration_minutes": 60},
        format="json",
    )
    assert irrig.status_code == 201
