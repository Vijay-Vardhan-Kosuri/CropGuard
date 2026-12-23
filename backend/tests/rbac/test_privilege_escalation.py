import pytest


@pytest.mark.rbac
@pytest.mark.security
def test_admin_cannot_assign_super_admin_role(auth_client_for, create_user_with_role):
    target = create_user_with_role("target@test.local", "farmer")
    admin_client, _ = auth_client_for("admin")
    res = admin_client.post(
        f"/api/v1/users/{target.id}/assign-role/",
        {"role_code": "super_admin"},
        format="json",
    )
    assert res.status_code == 403


@pytest.mark.rbac
@pytest.mark.security
def test_self_registration_cannot_escalate_to_admin(api_client):
    res = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "attacker@test.local",
            "full_name": "Attacker",
            "password": "StrongPassword!2026",
            "password_confirm": "StrongPassword!2026",
            "role": "super_admin",
        },
        format="json",
    )
    assert res.status_code == 400
