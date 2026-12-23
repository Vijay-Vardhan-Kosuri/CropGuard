from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AssignRoleView, PermissionViewSet, RoleGroupViewSet, RoleViewSet

router = DefaultRouter()
router.register("roles", RoleViewSet, basename="rbac-roles")
router.register("permissions", PermissionViewSet, basename="rbac-permissions")
router.register("groups", RoleGroupViewSet, basename="rbac-groups")

urlpatterns = [
    path("", include(router.urls)),
    path("users/<uuid:user_id>/assign-role/", AssignRoleView.as_view(), name="rbac-assign-role"),
]
