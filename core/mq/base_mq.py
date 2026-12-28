from abc import abstractmethod
from typing import Awaitable, Callable

from utils.pattern import SingletonABCMeta

MessageHandler = Callable[[str], Awaitable[None]]


class BaseMQ(metaclass=SingletonABCMeta):

    @abstractmethod
    async def connect(self) -> None: ...

    @abstractmethod
    async def disconnect(self) -> None: ...

    @abstractmethod
    async def publish(self, topic: str, message: str) -> None: ...

    @abstractmethod
    async def subscribe(self, topic: str, callback: MessageHandler) -> None:
        """Chạy mãi cho tới khi bị cancel, nên cần chạy bằng BackgroundTasks."""
