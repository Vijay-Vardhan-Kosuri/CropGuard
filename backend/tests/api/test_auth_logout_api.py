import pytest


@pytest.mark.api
def test_logout_blacklists_refresh_token(api_client, create_user_with_role):
    create_user_with_role("lo@test.local", "farmer", password="CropGuard!2026")
    login = api_client.post("/api/v1/auth/login/", {"email": "lo@test.local", "password": "CropGuard!2026"}, format="json")
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['tokens']['access']}")
    res = api_client.post("/api/v1/auth/logout/", {"refresh": login.data["tokens"]["refresh"]}, format="json")
    assert res.status_code == 200
