"""Per-user per-ad frequency capping using Redis INCR + EXPIRE."""

from .redis_client import get_redis

ALLOW_LUA = """
local key = KEYS[1]
local cap = tonumber(ARGV[1])
local window = tonumber(ARGV[2])

if cap <= 0 then
    return 1
end

local current = tonumber(redis.call('GET', key) or '0')
if current >= cap then
    return 0
end

current = redis.call('INCR', key)
if current == 1 then
    redis.call('EXPIRE', key, window)
end

return 1
"""


def allow(user_key: str, ad_id: int, cap: int, window_seconds: int) -> bool:
    key = f"ad:freq:{user_key}:{ad_id}"
    result = get_redis().eval(ALLOW_LUA, 1, key, cap, window_seconds)
    return bool(result)


def rollback(user_key: str, ad_id: int) -> None:
    """Undo a frequency increment if budget reservation fails."""
    key = f"ad:freq:{user_key}:{ad_id}"
    current = get_redis().decr(key)
    if current <= 0:
        get_redis().delete(key)
