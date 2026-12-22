"""Redis Hash for report progress."""

from .redis_client import get_redis


def _key(request_id: int) -> str:
    return f"reports:progress:{request_id}"


def start(request_id: int) -> None:
    client = get_redis()
    client.hset(_key(request_id), mapping={"percent": 0, "message": "Starting...", "status": "processing"})
    client.expire(_key(request_id), 3600)


def update(request_id: int, percent: int, message: str) -> None:
    client = get_redis()
    client.hset(_key(request_id), mapping={"percent": percent, "message": message})


def finish(request_id: int) -> None:
    client = get_redis()
    client.hset(_key(request_id), mapping={"percent": 100, "message": "Done", "status": "finished"})


def get(request_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(request_id))
