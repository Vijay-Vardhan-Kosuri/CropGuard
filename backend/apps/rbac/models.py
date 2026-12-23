import uuid

from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Permission(TimeStampedModel):
    """Granular module-specific permission."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=64, db_index=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["module", "code"]

    def __str__(self):
        return f"{self.code} ({self.module})"


class Role(TimeStampedModel):
    """RBAC Role aggregating granular permissions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=64, unique=True, db_index=True)
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")
    hierarchy_level = models.PositiveSmallIntegerField(
        default=10,
        help_text="Higher value = higher authority. Super Admin = 100.",
    )
    is_system_role = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)
    permissions = models.ManyToManyField(Permission, related_name="roles", blank=True)

    class Meta:
        ordering = ["-hierarchy_level", "name"]

    def __str__(self):
        return self.name


class RoleGroup(TimeStampedModel):
    """Optional grouping of roles and users for organizational units."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    roles = models.ManyToManyField(Role, related_name="groups", blank=True)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="rbac_groups", blank=True
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserRoleAssignment(TimeStampedModel):
    """Links users to roles with assignment metadata and active flag."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="role_assignments",
    )
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name="user_assignments"
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_roles_history",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    notes = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        unique_together = [("user", "role")]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} -> {self.role.code}"
