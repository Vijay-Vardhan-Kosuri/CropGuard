from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AuditLogViewSet, SystemSettingViewSet

router = DefaultRouter()
router.register("audit-logs", AuditLogViewSet, basename="audit-logs")
router.register("system-settings", SystemSettingViewSet, basename="system-settings")

urlpatterns = [
    path("", include(router.urls)),
]
