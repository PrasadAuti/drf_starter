from django.contrib import admin
from .models import EHRSystem, Role

@admin.register(EHRSystem)
class EHRSystemAdmin(admin.ModelAdmin):
    """Admin interface for EHRSystem model - Django superadmin only."""
    list_display = ("name", "is_active", "created_at", "organization_count")

    def has_module_permission(self, request):
        """Only Django superadmin can see EHR Systems."""
        return request.user.is_superuser and getattr(request.user, "organization", None) is None

    list_filter = ("is_active", "created_at")
    search_fields = ("name", "description")
    readonly_fields = ("uuid", "created_at", "updated_at")

    fieldsets = (
        ("EHR System Details", {
            "fields": ("name", "description", "is_active")
        }),
        ("Metadata", {
            "fields": ("uuid", "created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

    def organization_count(self, obj):
        """Display count of organizations using this EHR system."""
        return obj.organization_set.count()

    organization_count.short_description = "Organizations Using"


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin interface for Role model - Django superadmin only."""
    list_display = ("name", "created_at")

    def has_module_permission(self, request):
        """Only Django superadmin can see Roles."""
        return request.user.is_superuser and getattr(request.user, "organization", None) is None

    list_filter = ("created_at",)
    search_fields = ("name", "description")
    readonly_fields = ("uuid", "created_at", "updated_at")

    fieldsets = (
        ("Role Details", {
            "fields": ("name", "description", "permissions")
        }),
        ("Metadata", {
            "fields": ("uuid", "created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
