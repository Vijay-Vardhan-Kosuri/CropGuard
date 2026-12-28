"""Unit tests for CropGuard RBAC serializers."""
from apps.rbac.serializers import PermissionSerializer, RoleGroupSerializer, RoleSerializer


def test_rbac_serializers_fields():
    assert "code" in PermissionSerializer.Meta.fields
    assert "name" in RoleSerializer.Meta.fields
    assert "name" in RoleGroupSerializer.Meta.fields
