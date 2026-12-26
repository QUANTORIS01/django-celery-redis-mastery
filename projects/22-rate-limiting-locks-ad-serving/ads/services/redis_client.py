"""Shared Redis client for ad serving services."""

import redis
from django.conf import settings

_client = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.Redis.from_url(
            settings.AD_REDIS_URL,
            decode_responses=True,
        )
    return _client
