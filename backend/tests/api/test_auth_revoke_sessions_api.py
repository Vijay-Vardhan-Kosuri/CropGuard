import pytest


@pytest.mark.api
def test_revoke_user_sessions_endpoint(api_client, create_user_with_role):
    create_user_with_role("rev@test.local", "farmer", password="CropGuard!2026")
    login = api_client.post("/api/v1/auth/login/", {"email": "rev@test.local", "password": "CropGuard!2026"}, format="json")
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['tokens']['access']}")
    res = api_client.delete("/api/v1/auth/sessions/")
    assert res.status_code == 200
    assert res.data["revoked_count"] >= 1
