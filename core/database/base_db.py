from abc import abstractmethod
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from utils.pattern import SingletonABCMeta


class BaseDB(metaclass=SingletonABCMeta):

    @abstractmethod
    async def start_db(self) -> None: ...

    @abstractmethod
    async def stop_db(self) -> None: ...

    @abstractmethod
    def session(self) -> AsyncSession:
        """Session dùng ngoài request: `async with db.session() as s: ...`"""

    @abstractmethod
    def get_write_session(self) -> AsyncIterator[AsyncSession]:
        """FastAPI dependency để ghi."""

    @abstractmethod
    def get_read_session(self) -> AsyncIterator[AsyncSession]:
        """FastAPI dependency để đọc."""
