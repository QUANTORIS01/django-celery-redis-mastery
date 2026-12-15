"""Per-run progress tracked in a Redis Hash."""

from django.conf import settings

from .redis_client import get_redis


def _key(run_id: str) -> str:
    return f"radar:progress:{run_id}"


def start(run_id: str, total: int) -> None:
    """Initialize progress for a scraping run."""
    client = get_redis()
    client.hset(
        _key(run_id),
        mapping={"total": total, "done": 0, "failed": 0, "status": "running"},
    )
    client.expire(_key(run_id), 3600)


def increment(run_id: str, field: str = "done") -> None:
    """Increment a field (`done` or `failed`)."""
    client = get_redis()
    client.hincrby(_key(run_id), field, 1)


def finish(run_id: str, status: str = "finished") -> None:
    """Mark the run as finished."""
    client = get_redis()
    client.hset(_key(run_id), "status", status)


def get(run_id: str) -> dict:
    """Return the progress dict (empty if unknown)."""
    client = get_redis()
    return client.hgetall(_key(run_id))
