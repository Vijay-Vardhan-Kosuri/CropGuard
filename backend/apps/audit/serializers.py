from rest_framework import serializers

from .models import AuditLog, SystemSetting


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_email",
            "action",
            "resource_type",
            "resource_id",
            "severity",
            "ip_address",
            "user_agent",
            "details",
            "created_at",
        ]


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value", "description", "is_public", "updated_by", "updated_at"]
        read_only_fields = ["id", "updated_by", "updated_at"]
