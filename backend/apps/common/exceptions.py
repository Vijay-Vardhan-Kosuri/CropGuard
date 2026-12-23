import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("cropguard.exceptions")


def custom_exception_handler(exc, context):
    """Normalize DRF error responses into a consistent API envelope."""
    response = exception_handler(exc, context)
    if response is None:
        logger.exception("Unhandled server exception in %s", context.get("view"))
        return Response(
            {
                "error": {
                    "code": "internal_server_error",
                    "message": "An unexpected internal error occurred.",
                    "details": None,
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    detail = response.data
    message = "Request failed."
    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
    elif isinstance(detail, list) and detail:
        message = str(detail[0])

    response.data = {
        "error": {
            "code": getattr(exc, "default_code", "api_error"),
            "message": message,
            "details": detail,
        }
    }
    return response
