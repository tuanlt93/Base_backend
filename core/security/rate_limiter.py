import math

from redis.exceptions import RedisError

from config import CFG_RATE_LIMIT
from core.cache.redis_cache import RedisCache
from core.exceptions import TooManyRequestsError
from utils.logger import Logger

# Chạy trọn vẹn trong Redis nên nhiều container cùng trừ một xô vẫn đúng, và dùng
# giờ của Redis nên không phụ thuộc đồng hồ từng máy.
# Trả về 0 nếu còn token, ngược lại là số ms cần chờ để có token tiếp theo.
_TAKE_TOKEN = """
local rate, max_tokens = tonumber(ARGV[1]), tonumber(ARGV[2])
local time = redis.call('TIME')
local now = time[1] * 1000 + math.floor(time[2] / 1000)

local bucket = redis.call('HMGET', KEYS[1], 'tokens', 'updated_at')
local tokens = tonumber(bucket[1]) or max_tokens
local updated_at = tonumber(bucket[2]) or now
tokens = math.min(max_tokens, tokens + math.max(0, now - updated_at) * rate / 1000)

local wait = 0
if tokens >= 1 then
    tokens = tokens - 1
else
    wait = math.ceil((1 - tokens) * 1000 / rate)
end

redis.call('HSET', KEYS[1], 'tokens', tostring(tokens), 'updated_at', now)
redis.call('PEXPIRE', KEYS[1], math.ceil(max_tokens * 1000 / rate) + 1000)
return wait
"""


class RateLimiter:
    """Token bucket: token được cấp đều theo thời gian, tích lũy tối đa max_tokens."""

    def __init__(self, cache: RedisCache) -> None:
        self.__take_token = cache.client.register_script(_TAKE_TOKEN)
        self.__args = [CFG_RATE_LIMIT["tokens_per_second"], CFG_RATE_LIMIT["max_tokens"]]

    async def consume(self, key: str) -> None:
        """Dùng 1 token của key, raise TooManyRequestsError nếu đã hết."""
        try:
            wait_ms = await self.__take_token(keys=[f"rate_limit:{key}"], args=self.__args)
        except RedisError as e:
            # Redis lỗi thì tạm không giới hạn, để cả hệ thống không ngừng theo
            Logger().error(f"Rate limit is off, Redis unavailable: {e}")
            return
        if wait_ms:
            raise TooManyRequestsError(retry_after=math.ceil(wait_ms / 1000))
