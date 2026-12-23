import pytest


@pytest.mark.api
def test_login_history_and_sessions(api_client, create_user_with_role):
    create_user_with_role("sess@test.local", "farmer", password="CropGuard!2026")
    login = api_client.post("/api/v1/auth/login/", {"email": "sess@test.local", "password": "CropGuard!2026"}, format="json")
    assert login.status_code == 200
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['tokens']['access']}")

    hist = api_client.get("/api/v1/auth/login-history/")
    assert hist.status_code == 200
    assert hist.data["count"] >= 1

    sess = api_client.get("/api/v1/auth/sessions/")
    assert sess.status_code == 200
    assert len(sess.data) >= 1
