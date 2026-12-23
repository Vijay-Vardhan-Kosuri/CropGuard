import pytest


@pytest.mark.unit
def test_user_get_permission_codes_returns_sorted_unique(create_user_with_role):
    u = create_user_with_role("perm_u@test.local", "farmer")
    perms = u.get_permission_codes()
    assert perms == sorted(set(perms))
    assert "farms.manage_own" in perms
