import pytest


@pytest.mark.api
def test_register_login_and_profile(api_client):
    reg = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "newfarmer@test.local",
            "full_name": "New Farmer",
            "preferred_location": "Pune,IN",
            "password": "StrongPassword!2026",
            "password_confirm": "StrongPassword!2026",
        },
        format="json",
    )
    assert reg.status_code == 201
    token = reg.data["tokens"]["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    prof = api_client.get("/api/v1/auth/profile/")
    assert prof.status_code == 200
    assert prof.data["email"] == "newfarmer@test.local"
    assert "farmer" in prof.data["roles"]
