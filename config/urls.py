from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from django.conf import settings

urlpatterns = [
    path("admin/", admin.site.urls),
    # your api routes go here
]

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
