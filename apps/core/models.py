import uuid
from django.db import models
from django.utils import timezone


class BaseModel(models.Model):
    """Unified abstract base – UUID PK + timestamps."""
    uuid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=["created_at"], name="%(app_label)s_%(class)s_created_idx"),
            models.Index(fields=["updated_at"], name="%(app_label)s_%(class)s_updated_idx"),
        ]


class TenantModel(BaseModel):
    """
    Abstract model for tenant-scoped tables.
    
    Note: With django-tenants, models in TENANT_APPS are automatically isolated
    in each tenant's schema. This model is kept for reference/organization FK if needed.
    For complete isolation, just place your models in TENANT_APPS - no organization FK needed.
    
    If you need cross-tenant relationships, use organization FK.
    """
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="%(app_label)s_%(class)s_set",
        null=True,
        blank=True,
        help_text="Optional: for cross-tenant references or analytics"
    )

    class Meta(BaseModel.Meta):
        abstract = True
        indexes = BaseModel.Meta.indexes + [
            models.Index(fields=["organization"], name="%(app_label)s_%(class)s_org_idx"),
        ]


class EHRSystem(BaseModel):
    """Represents an EHR vendor/system that integrates with the platform."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_active"], name="ehr_system_active_idx"),
        ]

    def __str__(self):
        return self.name


class Role(BaseModel):
    """Defines system roles and associated permissions."""
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    permissions = models.JSONField(default=dict)

    class Meta:
        indexes = [
            models.Index(fields=["name"], name="role_name_idx"),
        ]

    def __str__(self):
        return self.name
