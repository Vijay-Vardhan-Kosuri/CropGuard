import pytest
from apps.rbac.definitions import ROLE_DEFINITIONS
from apps.rbac.models import Role


@pytest.mark.unit
def test_all_eight_roles_exist_with_hierarchy():
    assert len(ROLE_DEFINITIONS) == 8
    for code in ROLE_DEFINITIONS:
        assert Role.objects.filter(code=code, is_active=True).exists()
    sa = Role.objects.get(code="super_admin")
    farmer = Role.objects.get(code="farmer")
    assert sa.hierarchy_level > farmer.hierarchy_level
