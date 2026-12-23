import pytest
from rest_framework.exceptions import ValidationError
from apps.common.exceptions import custom_exception_handler


@pytest.mark.unit
def test_custom_exception_handler_formats_drf_errors():
    exc = ValidationError({"email": ["Invalid email"]})
    resp = custom_exception_handler(exc, {"view": None})
    assert resp.status_code == 400
    assert "error" in resp.data
    assert resp.data["error"]["code"] == "invalid"
