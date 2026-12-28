import json
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import RedisError

from config import CFG_REDIS
from utils.logger import Logger
from .base_cache import BaseCache


class RedisCache(BaseCache):
    """
    Cache chỉ để tăng tốc: Redis lỗi thì ghi log và coi như cache miss,
    không làm hỏng request. Client tự kết nối lại khi Redis hoạt động trở lại.
    """

    def __init__(self) -> None:
        # Redis() chưa mở kết nối, chỉ kết nối khi chạy lệnh đầu tiên
        self.__client = Redis(
            host=CFG_REDIS.get("host") or "127.0.0.1",
            port=CFG_REDIS.get("port") or 6379,
            db=CFG_REDIS.get("db") or 0,
            username=CFG_REDIS.get("user"),
            password=CFG_REDIS.get("password"),
            decode_responses=True,
            socket_connect_timeout=1,
        )

    @property
    def client(self) -> Redis:
        """Client dùng chung cho các thành phần khác (MQ, stream)."""
        return self.__client

    async def connect(self) -> None:
        try:
            await self.__client.ping()
            Logger().info("Connected to Redis successfully")
        except RedisError as e:
            Logger().error(f"Redis unavailable, running without cache: {e}")

    async def disconnect(self) -> None:
        await self.__client.aclose()

    async def get(self, key: str) -> Any | None:
        try:
            raw = await self.__client.get(key)
        except RedisError as e:
            Logger().warning(f"Cache get '{key}' failed: {e}")
            return None
        return None if raw is None else json.loads(raw)

    async def set(self, key: str, value: Any, ttl: int = 600) -> None:
        """value phải serialize được sang JSON, ttl tính bằng giây."""
        try:
            await self.__client.set(key, json.dumps(value), ex=ttl)
        except RedisError as e:
            Logger().warning(f"Cache set '{key}' failed: {e}")

    async def delete(self, key: str) -> None:
        try:
            await self.__client.delete(key)
        except RedisError as e:
            Logger().warning(f"Cache delete '{key}' failed: {e}")
