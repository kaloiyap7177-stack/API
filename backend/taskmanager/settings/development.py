"""
Development settings — overrides base.py for local development.
"""

import os
import sys

# Make sure the backend directory is on the Python path
BASE_DIR_PARENT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR_PARENT not in sys.path:
    sys.path.insert(0, BASE_DIR_PARENT)

from .base import *  # noqa: F401, F403

# ── Development overrides ──────────────────────────────────────────────────
DEBUG = True

# Show SQL queries in the terminal
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{levelname}] {asctime} {module} — {message}",
            "style": "{",
        },
        "simple": {"format": "[{levelname}] {message}", "style": "{"},
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "django.db.backends": {
            "handlers": ["console"],
            "level": "WARNING",  # set to DEBUG to see SQL queries
            "propagate": False,
        },
    },
}
