import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.integration
def test_auth_to_dashboard_workflow(api_client, create_user_with_role):
    user = create_user_with_role("flow1@test.local", "farmer", password="CropGuard!2026")
    create_sample_farm_bundle(user)

    login = api_client.post("/api/v1/auth/login/", {"email": "flow1@test.local", "password": "CropGuard!2026"}, format="json")
    assert login.status_code == 200
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['tokens']['access']}")

    dash = api_client.get("/api/v1/dashboard/")
    assert dash.status_code == 200
    assert dash.data["summary"]["total_farms"] == 1
    assert dash.data["summary"]["active_crops"] == 1
