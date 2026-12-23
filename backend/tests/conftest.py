from io import BytesIO

import numpy as np
import pytest
from PIL import Image
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.rbac.definitions import sync_rbac_definitions
from apps.rbac.models import Role, UserRoleAssignment


@pytest.fixture(autouse=True)
def _rbac_seeded(db):
    sync_rbac_definitions()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user_with_role(db):
    def _make(email: str, role_code: str, password: str = "CropGuardTest!2026", is_superuser: bool = False):
        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=f"Test {role_code.replace('_', ' ').title()}",
            preferred_location="Pune,IN",
            region="Maharashtra",
            is_email_verified=True,
            is_superuser=is_superuser,
            is_staff=is_superuser or role_code == "admin",
        )
        role = Role.objects.get(code=role_code)
        UserRoleAssignment.objects.create(user=user, role=role)
        return user

    return _make


@pytest.fixture
def auth_client_for(create_user_with_role):
    def _make(role_code: str, email: str | None = None):
        user = create_user_with_role(email or f"{role_code}@test.local", role_code)
        client = APIClient()
        client.force_authenticate(user=user)
        return client, user

    return _make


@pytest.fixture
def make_leaf_image_bytes():
    """Create a synthetic green/lesion leaf image in memory (PNG or JPEG)."""

    def _make(fmt: str = "PNG", diseased: bool = False, size=(128, 128)) -> bytes:
        arr = np.zeros((size[1], size[0], 3), dtype=np.uint8)
        # Healthy green leaf background
        arr[:, :, 0] = 55
        arr[:, :, 1] = 155
        arr[:, :, 2] = 45
        if diseased:
            # Add brown/yellow necrotic lesions
            arr[20:70, 20:75, 0] = 150
            arr[20:70, 20:75, 1] = 85
            arr[20:70, 20:75, 2] = 35
        img = Image.fromarray(arr, mode="RGB")
        buf = BytesIO()
        img.save(buf, format=fmt)
        return buf.getvalue()

    return _make


@pytest.fixture
def make_blank_image_bytes():
    """Create a solid non-plant image for unsupported/irrelevant image testing."""

    def _make(color=(240, 240, 240), size=(128, 128)) -> bytes:
        img = Image.new("RGB", size, color=color)
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    return _make
