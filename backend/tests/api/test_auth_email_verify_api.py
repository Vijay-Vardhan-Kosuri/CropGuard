import pytest


@pytest.mark.api
def test_email_verification_endpoint(api_client):
    reg = api_client.post(
        "/api/v1/auth/register/",
        {"email": "ev@test.local", "full_name": "EV User", "password": "StrongPassword!2026", "password_confirm": "StrongPassword!2026"},
        format="json",
    )
    token = reg.data["verification_token"]
    ver = api_client.post("/api/v1/auth/verify-email/", {"token": token}, format="json")
    assert ver.status_code == 200
