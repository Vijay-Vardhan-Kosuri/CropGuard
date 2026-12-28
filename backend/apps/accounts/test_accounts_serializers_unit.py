"""Unit tests for CropGuard accounts serializers."""
from apps.accounts.serializers import ChangePasswordSerializer, LoginSerializer, UserSummarySerializer


def test_accounts_serializers_expose_expected_fields():
    assert "email" in UserSummarySerializer.Meta.fields
    assert "password" in LoginSerializer().fields
    assert "new_password" in ChangePasswordSerializer().fields
