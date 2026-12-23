from rest_framework import permissions, viewsets

from apps.rbac.permissions import HasRBACPermission

from .models import AuditLog, SystemSetting
from .serializers import AuditLogSerializer, SystemSettingSerializer
from .services import log_audit_event


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only searchable audit trail restricted to authorized roles."""

    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "audit.view"
    filterset_fields = ["action", "resource_type", "severity", "actor_email"]
    search_fields = ["action", "actor_email", "resource_type", "resource_id"]
    ordering_fields = ["created_at", "severity", "action"]


class SystemSettingViewSet(viewsets.ModelViewSet):
    """Platform configuration settings managed by Super Admin."""

    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": ["system.settings", "audit.view"],
        "retrieve": ["system.settings", "audit.view"],
        "create": "system.settings",
        "update": "system.settings",
        "partial_update": "system.settings",
        "destroy": "system.settings",
    }

    def perform_create(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        log_audit_event(
            actor=self.request.user,
            action="system.setting_created",
            resource_type="SystemSetting",
            resource_id=str(obj.id),
            details={"key": obj.key},
            request=self.request,
        )

    def perform_update(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        log_audit_event(
            actor=self.request.user,
            action="system.setting_updated",
            resource_type="SystemSetting",
            resource_id=str(obj.id),
            details={"key": obj.key},
            request=self.request,
        )
