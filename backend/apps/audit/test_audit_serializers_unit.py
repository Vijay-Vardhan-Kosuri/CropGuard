"""Unit tests for CropGuard audit serializers."""
from apps.audit.serializers import AuditLogSerializer, SystemSettingSerializer


def test_audit_serializers_fields():
    assert "action" in AuditLogSerializer.Meta.fields
    assert "key" in SystemSettingSerializer.Meta.fields
