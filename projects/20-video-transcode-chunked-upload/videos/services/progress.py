"""Redis Hash for transcode progress."""

from .redis_client import get_redis


def _key(video_id: int) -> str:
    return f"videos:progress:{video_id}"


def start(video_id: int, total: int) -> None:
    client = get_redis()
    client.hset(_key(video_id), mapping={"transcoded": 0, "total": total, "status": "transcoding"})
    client.expire(_key(video_id), 3600)


def increment(video_id: int) -> None:
    client = get_redis()
    client.hincrby(_key(video_id), "transcoded", 1)


def finish(video_id: int) -> None:
    client = get_redis()
    client.hset(_key(video_id), "status", "finished")


def get(video_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(video_id))
