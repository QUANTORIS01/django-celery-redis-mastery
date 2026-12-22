"""Distributed lock per report request."""

from .redis_client import get_redis


def acquire(request_id: int) -> bool:
    client = get_redis()
    return bool(
        client.set(
            f"reports:lock:{request_id}",
            "1",
            nx=True,
            ex=300,
        )
    )


def release(request_id: int) -> None:
    client = get_redis()
    client.delete(f"reports:lock:{request_id}")
