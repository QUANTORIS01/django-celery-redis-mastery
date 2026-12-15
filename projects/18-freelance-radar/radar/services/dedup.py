"""Redis Set-based dedup to avoid re-processing the same post."""

from django.conf import settings

from .redis_client import get_redis


def _key(source_slug: str) -> str:
    return f"{settings.RADAR_DEDUP_KEY}:{source_slug}"


def is_duplicate(source_slug: str, external_id: str) -> bool:
    """Return True if we have seen this (source, external_id) before."""
    client = get_redis()
    return bool(client.sismember(_key(source_slug), external_id))


def mark_seen(source_slug: str, external_id: str) -> None:
    """Record a (source, external_id) pair as seen."""
    client = get_redis()
    client.sadd(_key(source_slug), external_id)


def mark_many_seen(source_slug: str, external_ids: list[str]) -> None:
    """Bulk-record seen IDs in a single roundtrip."""
    if not external_ids:
        return
    client = get_redis()
    client.sadd(_key(source_slug), *external_ids)


def is_duplicate_many(source_slug: str, external_ids: list[str]) -> list[bool]:
    """Bulk-check duplicates. Returns a bool list aligned with input."""
    if not external_ids:
        return []
    client = get_redis()
    pipeline = client.pipeline()
    for ext_id in external_ids:
        pipeline.sismember(_key(source_slug), ext_id)
    return [bool(v) for v in pipeline.execute()]
