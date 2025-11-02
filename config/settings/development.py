from .base import *


# ---------------------------------------------------------------------------
# Static and Media Files
# ---------------------------------------------------------------------------
STATIC_URL = '/static/'
MEDIA_URL = '/media/'

STATIC_ROOT = "/tmp/staticfiles"
MEDIA_ROOT = "/tmp/media"

# ---------------------------------------------------------------------------
# Development-specific logging (verbose + debug level)
# ---------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{levelname}] {asctime} {module}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "DEBUG",
    },
}
