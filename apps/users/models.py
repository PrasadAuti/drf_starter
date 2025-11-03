from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone

from apps.core.models import BaseModel, Role
from .managers import UserManager


class User(BaseModel, AbstractBaseUser, PermissionsMixin):
    """
    Represents both platform-level users (super admins) and
    tenant-level users (organization members).
    """

    organization = models.ForeignKey(
        "organizations.Organization",  # String reference to avoid circular import
        on_delete=models.PROTECT,
        related_name="+",  # Disable reverse relation to avoid cross-schema resolution issues
        blank=True,
        null=True,  # ✅ superuser won't belong to any org
        help_text="Optional: For cross-tenant references. With django-tenants, the schema itself represents the organization. Note: This FK works for reference, but tenant data is actually isolated by schema.",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="+",  # Disable reverse relation - Role (SHARED) can't have FK to User (TENANT)
        blank=True,
        null=True,
    )
    email = models.EmailField(max_length=255, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    last_login = models.DateTimeField(blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta(BaseModel.Meta):
        db_table = "users"
        indexes = BaseModel.Meta.indexes + [
            models.Index(fields=["organization"], name="idx_users_org"),
            models.Index(fields=["email"], name="idx_users_email"),
            models.Index(fields=["role"], name="idx_users_role"),
            models.Index(fields=["is_active"], name="idx_users_active"),
            models.Index(fields=["organization", "is_active"], name="idx_users_org_active"),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} <{self.email}>"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_platform_user(self):
        """Returns True if user is a super admin or support user."""
        return self.organization is None


# class Invite(BaseModel):
#     organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="+")  # Disable reverse relation for cross-schema FK
#     email = models.EmailField()
#     role = models.ForeignKey(Role, on_delete=models.PROTECT)
#     token = models.CharField(max_length=255, unique=True)
#     created_by = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, related_name="sent_invites")
#     accepted_by = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="accepted_invites")
#     accepted_at = models.DateTimeField(null=True, blank=True)
#     expires_at = models.DateTimeField()
#     is_used = models.BooleanField(default=False)
    