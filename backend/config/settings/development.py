from .base import *  # noqa: F401, F403

DEBUG = True

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "cropguard-dev-cache",
    }
}

CELERY_TASK_ALWAYS_EAGER = True
