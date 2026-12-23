import pytest


@pytest.mark.api
def test_admin_can_activate_and_deactivate_user(auth_client_for, create_user_with_role):
    target = create_user_with_role("managed@test.local", "farmer")
    admin_client, _ = auth_client_for("admin")

    res = admin_client.post(f"/api/v1/users/{target.id}/deactivate/")
    assert res.status_code == 200
    assert res.data["is_active"] is False

    res2 = admin_client.post(f"/api/v1/users/{target.id}/activate/")
    assert res2.status_code == 200
    assert res2.data["is_active"] is True
