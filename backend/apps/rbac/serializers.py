from rest_framework import serializers

from .models import Permission, Role, RoleGroup, UserRoleAssignment


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "hierarchy_level",
            "is_system_role",
            "is_active",
            "permissions",
            "permission_codes",
            "created_at",
        ]

    def create(self, validated_data):
        codes = validated_data.pop("permission_codes", [])
        role = Role.objects.create(**validated_data)
        if codes:
            role.permissions.set(Permission.objects.filter(code__in=codes))
        return role

    def update(self, instance, validated_data):
        codes = validated_data.pop("permission_codes", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if codes is not None:
            instance.permissions.set(Permission.objects.filter(code__in=codes))
        return instance


class RoleGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleGroup
        fields = ["id", "name", "description", "is_active", "roles", "members", "created_at"]


class UserRoleAssignmentSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = UserRoleAssignment
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_code",
            "role_name",
            "assigned_by",
            "is_active",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "assigned_by", "created_at"]
