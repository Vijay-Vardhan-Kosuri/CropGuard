import pytest


@pytest.mark.security
def test_unauthenticated_requests_rejected(api_client):
    for url in ["/api/v1/farms/", "/api/v1/dashboard/", "/api/v1/audit-logs/", "/api/v1/disease-detection/history/"]:
        assert api_client.get(url).status_code == 401


@pytest.mark.security
def test_deactivated_user_cannot_login(api_client, create_user_with_role):
    user = create_user_with_role("inactive@test.local", "farmer", password="CropGuard!2026")
    user.is_active = False
    user.save()
    res = api_client.post("/api/v1/auth/login/", {"email": "inactive@test.local", "password": "CropGuard!2026"}, format="json")
    assert res.status_code == 401
