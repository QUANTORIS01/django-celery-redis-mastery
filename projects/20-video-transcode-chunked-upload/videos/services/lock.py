"""Distributed lock per video (prevents double-transcode)."""

from django.conf import settings

from .redis_client import get_redis


def acquire(video_id: int) -> bool:
    client = get_redis()
    return bool(
        client.set(
            f"videos:lock:{video_id}",
            "1",
            nx=True,
            ex=settings.VIDEO_LOCK_TTL,
        )
    )


def release(video_id: int) -> None:
    client = get_redis()
    client.delete(f"videos:lock:{video_id}")
