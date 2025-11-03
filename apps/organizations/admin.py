from django.contrib import admin
from django.contrib.admin import TabularInline
from django_tenants.admin import TenantAdminMixin
from django.utils.html import format_html
from .models import Organization, Domain, SubscriptionPlan, Subscription


def get_user_inline():
    """Lazy import User model to avoid circular dependency during migrations."""
    from apps.users.models import User
    
    class UserInline(TabularInline):
        """Inline admin for Organization users."""
        model = User
        extra = 0
        fields = ("email", "first_name", "last_name", "role", "phone", "is_active", "is_staff", "last_login")
        readonly_fields = ("email", "last_login")
        can_delete = True
        show_change_link = True
        
        def has_add_permission(self, request, obj=None):
            """Disable adding users via inline - use User admin instead."""
            return False
    
    return UserInline


class SubscriptionInline(TabularInline):
    """Inline admin for Organization subscriptions."""
    model = Subscription
    extra = 0
    fields = ("plan", "status", "start_date", "end_date", "auto_renew")
    readonly_fields = ("start_date",)


@admin.register(Organization)
class OrganizationAdmin(TenantAdminMixin, admin.ModelAdmin):
    """Admin interface for Organization model - Django superadmin only."""
    list_display = ("schema_name", "email", "phone", "city", "state", "ehr_system", "is_active")
    list_filter = ("is_active", "ehr_system", "country", "state")
    search_fields = ("schema_name", "email", "phone", "city", "state")
    readonly_fields = ("schema_name",)
    
    def has_module_permission(self, request):
        """Only Django superadmin can see Organizations."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        return False
    
    def has_view_permission(self, request, obj=None):
        """Only Django superadmin can view organizations."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        return False
    
    def has_add_permission(self, request):
        """Only Django superadmin can create organizations."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        return False
    
    def has_change_permission(self, request, obj=None):
        """Only Django superadmin can change organizations."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Only Django superadmin can delete organizations."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        return False
    fieldsets = (
        ("Basic Information", {
            "fields": ("name", "email", "phone", "is_active")
        }),
        ("Address", {
            "fields": ("address", "city", "state", "country", "postal_code")
        }),
        ("EHR System", {
            "fields": ("ehr_system",)
        }),
        ("Tenant Information", {
            "fields": ("schema_name",)
        }),
    )
    
    def get_inlines(self, request, obj):
        """Dynamically add UserInline to avoid import issues during migrations."""
        inlines = [SubscriptionInline]
        try:
            inlines.append(get_user_inline())
        except Exception:
            # User model not available (during migrations)
            pass
        return inlines
    
    inlines = [SubscriptionInline]  # Default inlines


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    """Admin interface for Domain model - tenant routing."""
    list_display = ("domain", "tenant", "is_primary")
    list_filter = ("is_primary",)
    search_fields = ("domain", "tenant__schema_name")


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    """Admin interface for SubscriptionPlan model - Django superadmin only."""
    
    def has_module_permission(self, request):
        """Only Django superadmin can see Subscription Plans."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        return False
    list_display = ("name", "price", "billing_cycle", "max_users", "max_patients", "is_active", "created_at")
    list_filter = ("is_active", "billing_cycle", "created_at")
    search_fields = ("name", "description")
    readonly_fields = ("uuid", "created_at", "updated_at")
    fieldsets = (
        ("Plan Details", {
            "fields": ("name", "description", "price", "billing_cycle", "is_active")
        }),
        ("Limits", {
            "fields": ("max_users", "max_patients", "features")
        }),
        ("Metadata", {
            "fields": ("uuid", "created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    """Admin interface for Subscription model."""
    list_display = ("organization", "plan", "status", "start_date", "end_date", "auto_renew", "created_at")
    list_filter = ("status", "plan", "auto_renew", "start_date", "created_at")
    search_fields = ("organization__name", "organization__email", "plan__name")
    readonly_fields = ("uuid", "created_at", "updated_at")
    
    def get_queryset(self, request):
        """Filter subscriptions based on user type."""
        qs = super().get_queryset(request)
        # Django superadmin sees all subscriptions
        if request.user.is_superuser and request.user.organization is None:
            return qs
        # Org users see only their org's subscriptions
        if request.user.organization:
            return qs.filter(organization=request.user.organization)
        return qs.none()
    
    def has_change_permission(self, request, obj=None):
        """Django superadmin can view, org users can manage their org's subscriptions."""
        if request.user.is_superuser and request.user.organization is None:
            return True
        if obj and request.user.organization:
            return obj.organization == request.user.organization
        return False
    fieldsets = (
        ("Subscription Details", {
            "fields": ("organization", "plan", "status")
        }),
        ("Dates", {
            "fields": ("start_date", "end_date", "auto_renew")
        }),
        ("Metadata", {
            "fields": ("uuid", "created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
