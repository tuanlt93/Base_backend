from asyncio_mqtt import Client

from utils.logger import Logger
from .base_mq import BaseMQ, MessageHandler


class MQTTMQ(BaseMQ):
    """Cần cài thêm: pip install asyncio-mqtt"""

    def __init__(self, host: str = "localhost") -> None:
        self.__host = host
        self.__client: Client | None = None

    async def connect(self) -> None:
        self.__client = Client(self.__host)
        await self.__client.connect()
        Logger().info("MQTT connected")

    async def disconnect(self) -> None:
        if self.__client:
            await self.__client.disconnect()
            self.__client = None

    async def publish(self, topic: str, message: str) -> None:
        await self.__client.publish(topic, message)

    async def subscribe(self, topic: str, callback: MessageHandler) -> None:
        # Lọc theo topic để nhiều subscriber trên cùng client không nhận nhầm tin
        async with self.__client.filtered_messages(topic) as messages:
            await self.__client.subscribe(topic)
            Logger().info(f"MQTT subscribed to {topic}")
            async for msg in messages:
                await callback(msg.payload.decode())
