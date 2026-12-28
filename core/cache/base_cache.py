from abc import abstractmethod
from typing import Any

from utils.pattern import SingletonABCMeta


class BaseCache(metaclass=SingletonABCMeta):

    @abstractmethod
    async def connect(self) -> None: ...

    @abstractmethod
    async def disconnect(self) -> None: ...

    @abstractmethod
    async def get(self, key: str) -> Any | None: ...

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = 600) -> None: ...

    @abstractmethod
    async def delete(self, key: str) -> None: ...
