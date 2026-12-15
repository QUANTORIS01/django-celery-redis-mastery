"""Distributed lock per source using Redis SET NX EX."""

from django.conf import settings

from .redis_client import get_redis


def acquire(source_slug: str) -> bool:
    """Try to acquire the lock for a source. Returns True on success."""
    client = get_redis()
    key = f"radar:lock:{source_slug}"
    return bool(
        client.set(key, "1", nx=True, ex=settings.RADAR_LOCK_TTL)
    )


def release(source_slug: str) -> None:
    """Release the lock for a source (safe no-op if not held)."""
    client = get_redis()
    client.delete(f"radar:lock:{source_slug}")
