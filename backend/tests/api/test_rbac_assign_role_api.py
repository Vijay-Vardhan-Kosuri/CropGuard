import pytest


@pytest.mark.api
def test_super_admin_can_assign_and_revoke_role(auth_client_for, create_user_with_role):
    sa_client, _ = auth_client_for("super_admin")
    target = create_user_with_role("assign_t@test.local", "farmer")

    res = sa_client.post(
        f"/api/v1/users/{target.id}/assign-role/",
        {"role_code": "field_officer", "is_active": True},
        format="json",
    )
    assert res.status_code == 200
    assert "field_officer" in target.get_role_codes()
