"""Token bucket rate limiter backed by Redis (Lua script, atomic)."""

import time

from django.conf import settings

from .redis_client import get_redis

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(bucket[1]) or capacity
local last = tonumber(bucket[2]) or now

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * (rate / capacity))
last = now

local allowed = 0
if tokens >= 1 then
  tokens = tokens - 1
  allowed = 1
end

redis.call('HMSET', key, 'tokens', tokens, 'last', last)
redis.call('EXPIRE', key, 120)
return allowed
"""


def allow_request(source_slug: str) -> bool:
    """Return True if a request to this source is allowed right now."""
    client = get_redis()
    rate = settings.RADAR_RATE_LIMIT_PER_MIN / 60.0
    capacity = settings.RADAR_RATE_LIMIT_PER_MIN
    now = int(time.time())
    key = f"radar:rate:{source_slug}"
    allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, rate, capacity, now)
    return bool(allowed)
