from django.db import models
from django_tenants.models import TenantMixin, DomainMixin
from apps.core.models import BaseModel, EHRSystem
from django.utils import timezone


class Organization(TenantMixin):
    """
    Tenant model - each organization is a tenant with its own PostgreSQL schema.
    This model is stored in the public/shared schema.
    
    TenantMixin provides:
    - schema_name (required): PostgreSQL schema name for this tenant
    - name (required): Tenant display name
    - created_on, updated_on: Timestamps
    - auto_create_schema: Auto-create schema on save
    - auto_drop_schema: Auto-delete schema on delete
    """
    auto_create_schema = True
    auto_drop_schema = False  # Set to True if you want to auto-delete schemas when org is deleted
    
    # Organization fields (TenantMixin already provides 'name')
    # Override 'name' field or use as-is from TenantMixin
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)

    ehr_system = models.ForeignKey(
        EHRSystem, null=True, blank=True, on_delete=models.SET_NULL
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=["email"], name="org_email_idx"),
            models.Index(fields=["is_active"], name="org_active_idx"),
        ]

    def __str__(self):
        return getattr(self, 'name', None) or self.schema_name


class Domain(DomainMixin):
    """
    Domain model for tenant routing.
    Each organization can have multiple domains (e.g., main domain + subdomain).
    """
    pass


class SubscriptionPlan(BaseModel):
    """Available subscription plans."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(
        max_length=20,
        choices=[("MONTHLY", "Monthly"), ("QUARTERLY", "Quarterly"), ("YEARLY", "Yearly")],
        default="MONTHLY",
    )
    max_users = models.PositiveIntegerField()
    max_patients = models.PositiveIntegerField()
    features = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_active"], name="subplan_active_idx"),
        ]

    def __str__(self):
        return f"{self.name} (${self.price}/{self.billing_cycle})"


class Subscription(BaseModel):
    """
    Tracks an organization's active subscription.
    This is a SHARED model (accessible across all tenants).
    """
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    status = models.CharField(
        max_length=20,
        choices=[
            ("ACTIVE", "Active"),
            ("SUSPENDED", "Suspended"),
            ("CANCELLED", "Cancelled"),
            ("EXPIRED", "Expired"),
        ],
        default="ACTIVE",
    )
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    auto_renew = models.BooleanField(default=True)

    class Meta:
        unique_together = ("organization", "plan")
        indexes = [
            models.Index(fields=["organization"], name="sub_org_idx"),
            models.Index(fields=["status"], name="sub_status_idx"),
        ]

    def __str__(self):
        return f"{self.organization.name} – {self.plan.name} ({self.status})"
