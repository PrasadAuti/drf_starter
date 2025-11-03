from pathlib import Path
from dotenv import load_dotenv
import os
import logging.config
import warnings
from datetime import timedelta

# ---------------------------------------------------------------------------
# Load environment variables
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)

# ---------------------------------------------------------------------------
# Core settings
# ---------------------------------------------------------------------------
SECRET_KEY = os.getenv("SECRET_KEY", "unsafe-secret-key")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")

if DEBUG and "*" in ALLOWED_HOSTS:
    warnings.warn("⚠️ Warning: ALLOWED_HOSTS includes '*', not recommended for production.")

# ---------------------------------------------------------------------------
# Applications - django-tenants Configuration
# ---------------------------------------------------------------------------
# SHARED_APPS: Apps that exist in the public schema (shared across all tenants)
# SHARED_APPS = [
#     "django_tenants",  # MUST be first
#     "django.contrib.contenttypes",
#     "django.contrib.sessions",
#     "django.contrib.messages",
#     "django.contrib.staticfiles",
    
#     # Third-party apps (shared)
#     "rest_framework",
#     "corsheaders",
#     "drf_spectacular",
#     "drf_spectacular_sidecar",
#     "apps.users",
    
#     # Local apps (shared - accessible across all tenants)
#     "apps.core",  # BaseModel, EHRSystem, Role (shared across all tenants)
#     "apps.organizations",  # Organization (Tenant), Domain, SubscriptionPlan, Subscription
# ]

# # TENANT_APPS: Apps that exist in each tenant's schema (tenant-specific data)
# TENANT_APPS = [
#     "django.contrib.admin",
#     "django.contrib.contenttypes",
#     "django.contrib.auth",
    
#     # Local apps (tenant-specific)
#     "apps.users",  # Users belong to specific tenants (Role FK handled via connection)
#     "apps.onboarding",  # Onboarding is tenant-specific
#     # Add tenant-specific apps here:
#     # "apps.patients",  # Will be added later
#     # "apps.appointments",  # Will be added later
# ]
SHARED_APPS = [
    "django_tenants",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.core",
    "apps.organizations",
]
TENANT_APPS = [
    "django.contrib.auth",
    "django.contrib.admin",
    "apps.users",
    "apps.onboarding",
]

INSTALLED_APPS = list(SHARED_APPS) + [app for app in TENANT_APPS if app not in SHARED_APPS]

# ---------------------------------------------------------------------------
# Middleware - django-tenants Configuration
# ---------------------------------------------------------------------------
MIDDLEWARE = [
    "django_tenants.middleware.main.TenantMainMiddleware",  # MUST be first - handles tenant routing
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ---------------------------------------------------------------------------
# Database (PostgreSQL) - Schema-Based Multi-Tenancy with django-tenants
# ---------------------------------------------------------------------------
# Using schema-based isolation: each tenant has its own PostgreSQL schema
# Complete database-level isolation for security and compliance

DATABASES = {
    "default": {
        "ENGINE": "django_tenants.postgresql_backend",  # Special engine for schema-based multi-tenancy
        "NAME": os.getenv("POSTGRES_DB"),
        "USER": os.getenv("POSTGRES_USER"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD"),
        "HOST": os.getenv("POSTGRES_HOST", "localhost"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
        # Connection settings for multi-tenant applications
        "CONN_MAX_AGE": int(os.getenv("DB_CONN_MAX_AGE", 600)),  # Connection pooling: reuse connections for 10 minutes
        "OPTIONS": {
            # Connection timeout
            "connect_timeout": 10,
            # Application name for database monitoring
            "application_name": "instant_auth_backend",
        },
    }
}

# Fail early if DB not configured
if not DATABASES["default"]["NAME"]:
    raise ValueError("❌ POSTGRES_DB not set in environment")

# Database router for django-tenants
DATABASE_ROUTERS = (
    "django_tenants.routers.TenantSyncRouter",
)


AUTH_USER_MODEL = 'users.User'

# ---------------------------------------------------------------------------
# django-tenants Configuration
# ---------------------------------------------------------------------------
# Schema-based multi-tenancy: Each tenant has its own PostgreSQL schema
# Tenant identification: Via domain/subdomain or custom header

# Tenant model (stored in public schema)
TENANT_MODEL = "organizations.Organization"

# Domain model for tenant routing
TENANT_DOMAIN_MODEL = "organizations.Domain"

# Show public schema in admin (for managing tenants)
SHOW_PUBLIC_IF_NO_TENANT_FOUND = True

# Schema search path (django-tenants uses this)
PG_EXTRA_SEARCH_PATHS = ["extensions"]  # Optional: for PostgreSQL extensions

# URL configuration for public schema (for accessing admin without tenant)
PUBLIC_SCHEMA_URLCONF = 'config.urls'

# ---------------------------------------------------------------------------
# Password validation
# ---------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = os.getenv("TIME_ZONE", "UTC")
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Django REST Framework
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "PAGE_SIZE": int(os.getenv("PAGE_SIZE", 10)),
}

# ---------------------------------------------------------------------------
# Simple JWT Settings
# ---------------------------------------------------------------------------
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
    # Custom token claim key for organization_id (will be added to token payload)
    "ORGANIZATION_ID_CLAIM": "organization_id",
    # Note: Custom serializer to include organization_id will be implemented in apps/users/serializers.py
    # "TOKEN_OBTAIN_SERIALIZER": "apps.users.serializers.CustomTokenObtainPairSerializer",
}

# ---------------------------------------------------------------------------
# DRF Spectacular Settings
# ---------------------------------------------------------------------------
SPECTACULAR_SETTINGS = {
    'TITLE': 'Instant Auth API',
    'DESCRIPTION': 'Multi-tenant healthcare management system API.',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}

# ---------------------------------------------------------------------------
# Django Admin Customization for Multi-Tenancy
# ---------------------------------------------------------------------------
# Admin site header and title customization
ADMIN_SITE_HEADER = "Instant Auth Admin"
ADMIN_SITE_TITLE = "Instant Auth Administration"
ADMIN_INDEX_TITLE = "Welcome to Instant Auth Administration"

# ---------------------------------------------------------------------------
# CORS Settings
# ---------------------------------------------------------------------------
CORS_ALLOW_ALL_ORIGINS = os.getenv("CORS_ALLOW_ALL_ORIGINS", "False").lower() == "true"
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = True

# ---------------------------------------------------------------------------
# Default primary key field
# ---------------------------------------------------------------------------
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
