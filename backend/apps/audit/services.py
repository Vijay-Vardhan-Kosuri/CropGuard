import logging

from .middleware import get_current_request
from .models import AuditLog

logger = logging.getLogger("cropguard.audit")


def log_audit_event(
    *,
    actor=None,
    action: str,
    resource_type: str,
    resource_id: str = "",
    details: dict | None = None,
    request=None,
    severity: str = "info",
):
    """Record a structured audit log entry safely without breaking primary transactions."""
    req = request or get_current_request()
    ip_address = None
    user_agent = ""
    if req is not None:
        xff = req.META.get("HTTP_X_FORWARDED_FOR")
        ip_address = xff.split(",")[0].strip() if xff else req.META.get("REMOTE_ADDR")
        user_agent = req.META.get("HTTP_USER_AGENT", "")[:512]

    actor_email = getattr(actor, "email", "") if actor else ""
    try:
        return AuditLog.objects.create(
            actor=actor if getattr(actor, "is_authenticated", False) else None,
            actor_email=actor_email,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            severity=severity,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details or {},
        )
    except Exception:
        logger.exception("Failed to write AuditLog for action=%s", action)
        return None
