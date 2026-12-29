from typing import AsyncIterator

from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import DATABASE_URL
from db_models.base import Base
from .base_db import BaseDB

_CREATE_ATTEMPTS = 5


class SqliteDB(BaseDB):
    def __init__(self) -> None:
        self.__engine = create_async_engine(
            DATABASE_URL,
            connect_args={"check_same_thread": False},
        )
        self.__session_factory = async_sessionmaker(self.__engine, expire_on_commit=False)

    async def start_db(self) -> None:
        # Nhiều process cùng khởi động có thể tạo trùng một bảng: thử lại thì
        # create_all sẽ bỏ qua các bảng đã có.
        for attempt in range(1, _CREATE_ATTEMPTS + 1):
            try:
                async with self.__engine.begin() as conn:
                    await conn.run_sync(Base.metadata.create_all)
                return
            except OperationalError:
                if attempt == _CREATE_ATTEMPTS:
                    raise

    async def stop_db(self) -> None:
        await self.__engine.dispose()

    def session(self) -> AsyncSession:
        return self.__session_factory()

    # SQLite chỉ có một file nên đọc và ghi dùng chung engine. Khi chuyển sang
    # DB có replica, chỉ cần trỏ get_read_session sang engine của replica.
    async def get_write_session(self) -> AsyncIterator[AsyncSession]:
        async with self.session() as session:
            yield session

    async def get_read_session(self) -> AsyncIterator[AsyncSession]:
        async with self.session() as session:
            yield session
