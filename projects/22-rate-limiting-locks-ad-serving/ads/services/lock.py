"""Token-based distributed lock: SET NX EX + Lua release."""

import uuid

from .redis_client import get_redis

RELEASE_LUA = """
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
"""


def acquire(key: str, ttl_seconds: int) -> str | None:
    """Return a token if the lock was acquired, otherwise None."""
    token = uuid.uuid4().hex
    ok = get_redis().set(key, token, nx=True, ex=ttl_seconds)
    return token if ok else None


def release(key: str, token: str | None) -> None:
    """Release only if the caller still owns the lock."""
    if token:
        get_redis().eval(RELEASE_LUA, 1, key, token)
