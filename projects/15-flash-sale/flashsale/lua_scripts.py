DECREMENT_STOCK_LUA = """
local current = tonumber(redis.call('GET', KEYS[1]) or ARGV[1])
if current <= 0 then
    return -1
end
redis.call('DECR', KEYS[1])
return current - 1
"""

ACQUIRE_LOCK_LUA = """
if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'EX', ARGV[2]) then
    return 1
end
return 0
"""

RELEASE_LOCK_LUA = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end
return 0
"""
