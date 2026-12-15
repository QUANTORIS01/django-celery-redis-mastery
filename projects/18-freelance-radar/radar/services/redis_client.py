"""Shared Redis client (uses the same URL as Celery broker)."""

import redis
from django.conf import settings


def get_redis() -> redis.Redis:
    """Return a Redis client connected to the broker database."""
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
