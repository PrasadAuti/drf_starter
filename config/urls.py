from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

# Customize admin site for multi-tenant application
admin.site.site_header = getattr(settings, "ADMIN_SITE_HEADER", "Instant Auth Admin")
admin.site.site_title = getattr(settings, "ADMIN_SITE_TITLE", "Instant Auth Administration")
admin.site.index_title = getattr(settings, "ADMIN_INDEX_TITLE", "Welcome to Instant Auth Administration")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/onboarding/", include("apps.onboarding.urls")),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# API Documentation - only in DEBUG mode
if settings.DEBUG:
    urlpatterns += [
        # raw schema (JSON/YAML)
        path("api/docs/schema/", SpectacularAPIView.as_view(), name="schema"),
        
        # Swagger UI
        path(
            "api/docs/",
            SpectacularSwaggerView.as_view(url_name="schema"),
            name="swagger-ui",
        ),
        
        # ReDoc UI
        path(
            "api/docs/redoc/",
            SpectacularRedocView.as_view(url_name="schema"),
            name="redoc-ui",
        ),
    ]
