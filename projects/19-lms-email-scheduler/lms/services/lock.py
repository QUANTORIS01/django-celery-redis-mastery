"""Distributed lock per reminder (prevents double-dispatch)."""

from django.conf import settings

from .redis_client import get_redis


def acquire(name: str) -> bool:
    client = get_redis()
    key = f"lms:lock:{name}"
    return bool(client.set(key, "1", nx=True, ex=settings.LMS_LOCK_TTL))


def release(name: str) -> None:
    client = get_redis()
    client.delete(f"lms:lock:{name}")
