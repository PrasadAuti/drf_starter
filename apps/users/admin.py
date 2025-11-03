from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.exceptions import PermissionDenied
from django.utils.html import format_html
from django.urls import reverse
from .models import User
from apps.organizations.models import Organization


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for User model with multi-tenant support."""
    list_display = ("email", "full_name", "organization", "role", "is_active", "is_staff", "is_superuser", "last_login")
    list_filter = ("is_active", "is_staff", "is_superuser", "organization", "role", "created_at")
    search_fields = ("email", "first_name", "last_name", "phone")
    readonly_fields = ("uuid", "last_login", "created_at", "updated_at")
    
    fieldsets = (
        (None, {
            "fields": ("email", "password")
        }),
        ("Personal Information", {
            "fields": ("first_name", "last_name", "phone")
        }),
        ("Organization & Role", {
            "fields": ("organization", "role")
        }),
        ("Permissions", {
            "fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")
        }),
        ("Important Dates", {
            "fields": ("last_login", "created_at", "updated_at")
        }),
        ("Metadata", {
            "fields": ("uuid",),
            "classes": ("collapse",)
        }),
    )
    
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "first_name", "last_name", "password1", "password2", "organization", "role", "phone")
        }),
        ("Permissions", {
            "fields": ("is_active", "is_staff", "is_superuser")
        }),
    )
    
    ordering = ("email",)
    filter_horizontal = ("groups", "user_permissions")
    
    def full_name(self, obj):
        """Display full name."""
        return obj.full_name
    full_name.short_description = "Full Name"
    
    def get_queryset(self, request):
        """Filter users based on user type."""
        qs = super().get_queryset(request)
        
        # Django superadmin (organization=None) can see all users
        if request.user.is_superuser and request.user.organization is None:
            return qs
        
        # Org superuser/user can only see users in their organization
        if request.user.organization:
            return qs.filter(organization=request.user.organization)
        
        return qs.none()
    
    def has_change_permission(self, request, obj=None):
        """Permission checks for user management."""
        # Django superadmin can change any user
        if request.user.is_superuser and request.user.organization is None:
            return True
        
        # Org superuser can change users in their org
        if obj and request.user.organization:
            return obj.organization == request.user.organization
        
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Permission checks for user deletion."""
        # Django superadmin can delete any user
        if request.user.is_superuser and request.user.organization is None:
            return True
        
        # Org superuser can delete users in their org (but not themselves)
        if obj and request.user.organization:
            if obj == request.user:
                return False  # Can't delete yourself
            return obj.organization == request.user.organization
        
        return False
    
    def save_model(self, request, obj, form, change):
        """Save user model - password is handled by Django's UserAdmin forms."""
        # Django superadmin can create users with organization (org superusers)
        # Django superadmin cannot create users without organization (would be another Django superadmin)
        if not change and request.user.is_superuser and request.user.organization is None:
            # Django superadmin creating a new user
            if not obj.organization_id:
                raise PermissionDenied(
                    "Django superadmin can only create organization users. "
                    "Platform superusers must be created via command line."
                )
        
        super().save_model(request, obj, form, change)


# @admin.register(Invite)
# class InviteAdmin(admin.ModelAdmin):
#     """Admin interface for Invite model."""
#     list_display = ("email", "organization", "role", "created_by", "is_used", "accepted_by", "expires_at", "created_at")
#     list_filter = ("is_used", "organization", "role", "expires_at", "created_at")
#     search_fields = ("email", "organization__name", "token")
#     readonly_fields = ("uuid", "token", "accepted_by", "accepted_at", "created_at", "updated_at")
#     fieldsets = (
#         ("Invite Details", {
#             "fields": ("organization", "email", "role")
#         }),
#         ("Status", {
#             "fields": ("is_used", "accepted_by", "accepted_at", "expires_at")
#         }),
#         ("Metadata", {
#             "fields": ("uuid", "token", "created_by", "created_at", "updated_at"),
#             "classes": ("collapse",)
#         }),
#     )
    
#     def save_model(self, request, obj, form, change):
#         """Auto-populate created_by if not set and this is a new invite."""
#         if not change and not obj.created_by_id:
#             obj.created_by = request.user
#         super().save_model(request, obj, form, change)
