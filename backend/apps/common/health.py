from django.core.cache import cache
from django.db import connection
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """System health check endpoint reporting DB, cache, and ML registry readiness."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        db_ok = False
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                db_ok = True
        except Exception:
            db_ok = False

        cache_ok = False
        try:
            cache.set("cropguard_health_ping", "ok", 5)
            cache_ok = cache.get("cropguard_health_ping") == "ok"
        except Exception:
            cache_ok = False

        from ml_pipeline.registry import get_registry_status

        ml_status = get_registry_status()

        overall = "healthy" if db_ok else "degraded"
        return Response(
            {
                "status": overall,
                "timestamp": timezone.now().isoformat(),
                "database": "connected" if db_ok else "error",
                "cache": "connected" if cache_ok else "unavailable",
                "ml_models": ml_status,
            }
        )
