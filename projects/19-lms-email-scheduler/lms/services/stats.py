"""Live counters per reminder (Redis Hash)."""

from .redis_client import get_redis


def _key(reminder_id: int) -> str:
    return f"lms:stats:{reminder_id}"


def start(reminder_id: int, total: int) -> None:
    client = get_redis()
    client.hset(_key(reminder_id), mapping={"total": total, "sent": 0, "failed": 0, "status": "running"})
    client.expire(_key(reminder_id), 86400)


def increment(reminder_id: int, field: str) -> None:
    client = get_redis()
    client.hincrby(_key(reminder_id), field, 1)


def finish(reminder_id: int) -> None:
    client = get_redis()
    client.hset(_key(reminder_id), "status", "finished")


def get(reminder_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(reminder_id))
