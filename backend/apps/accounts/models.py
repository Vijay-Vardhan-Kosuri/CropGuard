import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel


class UserManager(BaseUserManager):
    """Custom manager for CropGuard User model using email as unique identifier."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must provide an email address.")
        email = self.normalize_email(email)
        extra_fields.setdefault("is_active", True)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_email_verified", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """Primary user account model supporting farming profiles and RBAC integration."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30, blank=True, default="")
    profile_photo = models.ImageField(upload_to="profiles/", null=True, blank=True)

    # Agricultural & location preferences
    preferred_location = models.CharField(max_length=180, blank=True, default="")
    region = models.CharField(max_length=120, blank=True, default="")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    farming_experience_years = models.PositiveSmallIntegerField(default=0)
    primary_crops = models.JSONField(default=list, blank=True)
    bio = models.TextField(blank=True, default="")

    # Account status & verification
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    email_verification_token = models.CharField(max_length=128, blank=True, default="")
    password_reset_token = models.CharField(max_length=128, blank=True, default="")
    password_reset_expires_at = models.DateTimeField(null=True, blank=True)

    # Security settings
    two_factor_enabled = models.BooleanField(default=False)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    last_failed_login_at = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    password_changed_at = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email", "is_active"]),
            models.Index(fields=["region"]),
        ]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    def get_role_codes(self):
        """Return active RBAC role codes assigned to this user."""
        return list(
            self.role_assignments.filter(is_active=True, role__is_active=True).values_list(
                "role__code", flat=True
            )
        )

    def get_permission_codes(self):
        """Return effective permission codes across all active roles and groups."""
        if self.is_superuser:
            from apps.rbac.models import Permission

            return list(Permission.objects.values_list("code", flat=True))
        role_perms = set(
            self.role_assignments.filter(is_active=True, role__is_active=True).values_list(
                "role__permissions__code", flat=True
            )
        )
        group_perms = set(
            self.rbac_groups.filter(is_active=True).values_list(
                "roles__permissions__code", flat=True
            )
        )
        combined = (role_perms | group_perms) - {None}
        return sorted(combined)

    def has_role(self, role_code: str) -> bool:
        if self.is_superuser and role_code == "super_admin":
            return True
        return role_code in self.get_role_codes()

    def has_perm_code(self, perm_code: str) -> bool:
        if self.is_superuser or self.has_role("super_admin"):
            return True
        return perm_code in self.get_permission_codes()


class LoginHistory(TimeStampedModel):
    """Tracks successful and failed authentication attempts for security auditing."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="login_history", null=True, blank=True
    )
    email_attempted = models.EmailField(db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True, default="")
    success = models.BooleanField(default=False, db_index=True)
    failure_reason = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Login histories"


class UserSession(TimeStampedModel):
    """Tracks active/revoked user sessions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_sessions")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    last_activity_at = models.DateTimeField(default=timezone.now)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-last_activity_at"]
