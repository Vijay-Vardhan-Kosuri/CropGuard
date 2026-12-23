from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.audit.services import log_audit_event

from .models import Permission, Role, RoleGroup, UserRoleAssignment
from .permissions import HasRBACPermission
from .serializers import (
    PermissionSerializer,
    RoleGroupSerializer,
    RoleSerializer,
    UserRoleAssignmentSerializer,
)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.view"
    filterset_fields = ["module"]
    search_fields = ["code", "name"]


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": "rbac.view",
        "retrieve": "rbac.view",
        "create": "rbac.manage",
        "update": "rbac.manage",
        "partial_update": "rbac.manage",
        "destroy": "rbac.manage",
    }

    def perform_create(self, serializer):
        role = serializer.save(is_system_role=False)
        log_audit_event(
            actor=self.request.user,
            action="rbac.role_created",
            resource_type="Role",
            resource_id=str(role.id),
            details={"code": role.code},
            request=self.request,
        )

    def perform_update(self, serializer):
        role = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action="rbac.role_updated",
            resource_type="Role",
            resource_id=str(role.id),
            details={"code": role.code},
            request=self.request,
        )


class RoleGroupViewSet(viewsets.ModelViewSet):
    queryset = RoleGroup.objects.all()
    serializer_class = RoleGroupSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"


class AssignRoleView(APIView):
    """Assign or revoke a role for a user with privilege-escalation protection."""

    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"

    def post(self, request, user_id):
        target_user = get_object_or_404(User, id=user_id)
        role_code = request.data.get("role_code")
        role_id = request.data.get("role_id")
        is_active = request.data.get("is_active", True)
        notes = request.data.get("notes", "")

        if role_code:
            role = get_object_or_404(Role, code=role_code)
        elif role_id:
            role = get_object_or_404(Role, id=role_id)
        else:
            return Response(
                {"error": {"code": "missing_role", "message": "Provide role_code or role_id."}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Prevent privilege escalation: only Super Admin can assign/revoke Super Admin or Admin roles
        if role.code in ("super_admin", "admin") and not (
            request.user.is_superuser or request.user.has_role("super_admin")
        ):
            return Response(
                {
                    "error": {
                        "code": "privilege_escalation_denied",
                        "message": "Only Super Admin may assign or modify Admin/Super Admin roles.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        assignment, _ = UserRoleAssignment.objects.update_or_create(
            user=target_user,
            role=role,
            defaults={
                "assigned_by": request.user,
                "is_active": bool(is_active),
                "notes": notes,
            },
        )
        log_audit_event(
            actor=request.user,
            action="rbac.role_assigned" if is_active else "rbac.role_revoked",
            resource_type="UserRoleAssignment",
            resource_id=str(assignment.id),
            details={
                "target_user": target_user.email,
                "role": role.code,
                "is_active": bool(is_active),
            },
            request=request,
        )
        return Response(UserRoleAssignmentSerializer(assignment).data)
