from core.cache.redis_cache import RedisCache
from utils.logger import Logger
from .base_mq import BaseMQ, MessageHandler


class RedisMQ(BaseMQ):
    """
    Redis Pub/Sub: nhanh nhưng không lưu tin, consumer offline sẽ mất tin.
    Cần đảm bảo nhận đủ tin thì dùng RedisStream.
    """

    def __init__(self, cache: RedisCache) -> None:
        self.__redis = cache.client

    async def connect(self) -> None:
        await self.__redis.ping()

    async def disconnect(self) -> None:
        """Client thuộc về RedisCache nên không đóng ở đây."""

    async def publish(self, topic: str, message: str) -> None:
        await self.__redis.publish(topic, message)

    async def subscribe(self, topic: str, callback: MessageHandler) -> None:
        async with self.__redis.pubsub() as pubsub:
            await pubsub.subscribe(topic)
            Logger().info(f"Subscribed to Redis topic: {topic}")
            async for message in pubsub.listen():
                if message["type"] != "message":
                    continue
                try:
                    await callback(message["data"])
                except Exception as e:
                    Logger().error(f"Handler of '{topic}' failed: {e!r}")
