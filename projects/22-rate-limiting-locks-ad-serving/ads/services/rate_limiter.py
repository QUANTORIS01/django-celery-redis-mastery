"""Sliding-window rate limiter using a Redis sorted set + Lua."""

import time
import uuid

from .redis_client import get_redis

SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]

redis.call('ZREMRANGEBYSCORE', key, 0, now - window)

local count = redis.call('ZCARD', key)
if count >= limit then
    return 0
end

redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window)
return 1
"""


def allow(key: str, limit: int, window_seconds: int) -> bool:
    """Return True if the request is allowed under the limit."""
    if limit <= 0:
        return True

    now_ms = int(time.time() * 1000)
    member = f"{now_ms}:{uuid.uuid4().hex}"

    result = get_redis().eval(
        SLIDING_WINDOW_LUA,
        1,
        key,
        now_ms,
        window_seconds * 1000,
        limit,
        member,
    )
    return bool(result)


def ip_key(ip_address: str) -> str:
    return f"ad:rate:ip:{ip_address}"


def user_key(user_id) -> str:
    return f"ad:rate:user:{user_id}"
