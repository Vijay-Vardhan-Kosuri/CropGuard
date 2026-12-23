import pytest
from apps.accounts.models import User


@pytest.mark.unit
def test_create_user_requires_email():
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password="Password123!")


@pytest.mark.unit
def test_create_superuser_sets_flags():
    su = User.objects.create_superuser(email="su_unit@test.local", password="Password123!", full_name="SU")
    assert su.is_superuser is True
    assert su.is_staff is True
    assert su.is_email_verified is True
