from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from utils.logger import Logger
from .base_mq import BaseMQ, MessageHandler


class KafkaMQ(BaseMQ):
    """Cần cài thêm: pip install aiokafka"""

    def __init__(self, servers: str = "localhost:9092", group_id: str = "my-group") -> None:
        self.__servers = servers
        self.__group_id = group_id
        self.__producer: AIOKafkaProducer | None = None

    async def connect(self) -> None:
        self.__producer = AIOKafkaProducer(bootstrap_servers=self.__servers)
        await self.__producer.start()
        Logger().info("Kafka producer connected")

    async def disconnect(self) -> None:
        if self.__producer:
            await self.__producer.stop()
            self.__producer = None

    async def publish(self, topic: str, message: str) -> None:
        await self.__producer.send_and_wait(topic, message.encode())

    async def subscribe(self, topic: str, callback: MessageHandler) -> None:
        consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=self.__servers,
            group_id=self.__group_id,
            enable_auto_commit=True,
        )
        await consumer.start()
        Logger().info(f"Kafka consumer subscribed to {topic}")
        try:
            async for msg in consumer:
                await callback(msg.value.decode())
        finally:
            await consumer.stop()
