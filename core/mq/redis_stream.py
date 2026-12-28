import os
import socket

from redis.exceptions import ResponseError

from core.cache.redis_cache import RedisCache
from utils.logger import Logger
from .base_mq import BaseMQ, MessageHandler

_FIELD = "data"
_BATCH = 10


class RedisStream(BaseMQ):
    """
    Redis Stream với consumer group: mỗi tin được giao ít nhất một lần.
    Tin xử lý lỗi, hoặc của consumer đã chết, được giao lại sau retry_after_ms,
    vì vậy callback phải chịu được việc nhận trùng tin.
    """

    def __init__(self, cache: RedisCache, group: str = "workers",
                 retry_after_ms: int = 60_000, max_len: int = 100_000) -> None:
        self.__redis = cache.client
        self.__group = group
        self.__consumer = f"{socket.gethostname()}-{os.getpid()}"
        self.__retry_after_ms = retry_after_ms
        self.__max_len = max_len

    async def connect(self) -> None:
        await self.__redis.ping()

    async def disconnect(self) -> None:
        """Client thuộc về RedisCache nên không đóng ở đây."""

    async def publish(self, topic: str, message: str) -> None:
        await self.__redis.xadd(topic, {_FIELD: message}, maxlen=self.__max_len, approximate=True)

    async def subscribe(self, topic: str, callback: MessageHandler) -> None:
        await self.__ensure_group(topic)
        while True:
            for msg_id, fields in await self.__claim_stale(topic) + await self.__read_new(topic):
                try:
                    await callback(fields[_FIELD])
                except Exception as e:
                    Logger().error(f"Message {msg_id} of '{topic}' failed, will retry: {e!r}")
                else:
                    await self.__redis.xack(topic, self.__group, msg_id)

    async def __ensure_group(self, topic: str) -> None:
        try:
            await self.__redis.xgroup_create(topic, self.__group, id="0", mkstream=True)
        except ResponseError as e:
            if "BUSYGROUP" not in str(e):  # group đã tồn tại là bình thường
                raise

    async def __read_new(self, topic: str) -> list:
        events = await self.__redis.xreadgroup(
            self.__group, self.__consumer, {topic: ">"},
            count=_BATCH, block=min(5000, self.__retry_after_ms),
        )
        return events[0][1] if events else []

    async def __claim_stale(self, topic: str) -> list:
        # Dùng XPENDING + XCLAIM vì XAUTOCLAIM cần Redis >= 6.2
        pending = await self.__redis.xpending_range(
            topic, self.__group, min="-", max="+", count=_BATCH)
        ids = [p["message_id"] for p in pending
               if p["time_since_delivered"] >= self.__retry_after_ms]
        if not ids:
            return []
        claimed = await self.__redis.xclaim(
            topic, self.__group, self.__consumer, self.__retry_after_ms, ids)
        # Tin đã bị cắt khỏi stream không còn nội dung để xử lý
        return [(msg_id, fields) for msg_id, fields in claimed if fields]
