import pytest


@pytest.mark.api
def test_health_and_openapi_schema(api_client):
    health = api_client.get("/api/v1/health/")
    assert health.status_code == 200
    assert health.data["database"] == "connected"

    schema = api_client.get("/api/schema/")
    assert schema.status_code == 200
