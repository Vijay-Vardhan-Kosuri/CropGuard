from rest_framework import permissions


class HasRBACPermission(permissions.BasePermission):
    """Enforces granular RBAC permissions mapped per DRF view action."""

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.has_role("super_admin"):
            return True

        # Read-Only Auditor cannot perform write operations anywhere
        if user.has_role("read_only_auditor") and request.method not in permissions.SAFE_METHODS:
            self.message = "Read-Only Auditor accounts cannot modify or delete data."
            return False

        perm_map = getattr(view, "required_permission_map", None)
        if perm_map is not None:
            action = getattr(view, "action", None)
            required = perm_map.get(action)
        else:
            required = getattr(view, "required_permission", None)

        if not required:
            return True

        if isinstance(required, (list, tuple, set)):
            return any(user.has_perm_code(code) for code in required)
        return user.has_perm_code(required)


class IsOwnerOrPrivileged(permissions.BasePermission):
    """Object-level permission preventing IDOR across farmer/user private records."""

    message = "You do not have access to this private resource."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.has_role("super_admin") or user.has_role("admin"):
            return True

        # Read-Only Auditor can read but never mutate
        if user.has_role("read_only_auditor"):
            return request.method in permissions.SAFE_METHODS

        owner = getattr(obj, "owner", None) or getattr(obj, "user", None)
        if owner is None and hasattr(obj, "farm"):
            owner = getattr(obj.farm, "owner", None)
        if owner is None and hasattr(obj, "field"):
            owner = getattr(obj.field.farm, "owner", None)

        if owner is not None and owner.id == user.id:
            return True

        # Experts / Field Officers / Analysts with global view permission can read
        if request.method in permissions.SAFE_METHODS:
            view_all_perm = getattr(view, "view_all_permission", None)
            if view_all_perm and user.has_perm_code(view_all_perm):
                return True

        # Experts / Admins with explicit publish/review permission can act on recommendations
        publish_perm = getattr(view, "publish_permission", None)
        if publish_perm and user.has_perm_code(publish_perm):
            return True

        return False
