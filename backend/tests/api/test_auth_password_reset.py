import pytest


@pytest.mark.api
def test_password_reset_and_change_flow(api_client, create_user_with_role):
    create_user_with_role("reset@test.local", "farmer", password="OldPassword!2026")
    req = api_client.post("/api/v1/auth/password-reset/?debug=1", {"email": "reset@test.local"}, format="json")
    assert req.status_code == 200
    token = req.data["reset_token_preview"]
    assert token

    conf = api_client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"token": token, "new_password": "NewPassword!2026", "new_password_confirm": "NewPassword!2026"},
        format="json",
    )
    assert conf.status_code == 200

    login = api_client.post(
        "/api/v1/auth/login/", {"email": "reset@test.local", "password": "NewPassword!2026"}, format="json"
    )
    assert login.status_code == 200
