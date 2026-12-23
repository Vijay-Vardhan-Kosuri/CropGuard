import pytest


@pytest.mark.api
def test_authenticated_user_can_change_password(auth_client_for):
    client, user = auth_client_for("farmer", "cp@test.local")
    res = client.post(
        "/api/v1/auth/change-password/",
        {"current_password": "CropGuardTest!2026", "new_password": "NewStrongPass!2026", "new_password_confirm": "NewStrongPass!2026"},
        format="json",
    )
    assert res.status_code == 200
    user.refresh_from_db()
    assert user.check_password("NewStrongPass!2026")
