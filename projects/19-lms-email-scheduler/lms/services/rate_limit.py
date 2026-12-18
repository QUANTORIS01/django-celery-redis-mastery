"""Token bucket rate limiter (Lua, atomic) — protects SMTP providers."""

import time

from django.conf import settings

from .redis_client import get_redis

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local refill_rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(bucket[1]) or capacity
local last = tonumber(bucket[2]) or now

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * refill_rate)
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


def allow_request(bucket_name: str = "email") -> bool:
    """Return True if one email send is allowed right now."""
    client = get_redis()
    refill_rate = settings.LMS_EMAIL_RATE_LIMIT_PER_SEC
    capacity = settings.LMS_EMAIL_RATE_BUCKET_SIZE
    now = int(time.time())
    key = f"lms:rate:{bucket_name}"
    allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, refill_rate, capacity, now)
    return bool(allowed)
