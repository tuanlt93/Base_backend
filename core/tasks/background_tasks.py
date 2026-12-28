import asyncio
from typing import Coroutine

from utils.logger import Logger
from .base_tasks import BaseTasks


class BackgroundTasks(BaseTasks):
    """Quản lý các coroutine chạy nền theo tên."""

    def __init__(self) -> None:
        self.__tasks: dict[str, asyncio.Task] = {}

    def start_tasks(self, tasks: dict[str, Coroutine]) -> None:
        for name, coro in tasks.items():
            self.start_task(name, coro)

    def start_task(self, name: str, coro: Coroutine) -> None:
        if name in self.__tasks:
            coro.close()
            raise ValueError(f"Task '{name}' is already running")
        task = asyncio.create_task(coro, name=name)
        self.__tasks[name] = task
        task.add_done_callback(self.__on_done)
        Logger().info(f"[BackgroundTasks] Started task: {name}")

    async def stop_task(self, name: str) -> None:
        if task := self.__tasks.get(name):
            await self.__cancel(task)

    async def stop_tasks(self) -> None:
        await self.__cancel(*self.__tasks.values())

    @staticmethod
    async def __cancel(*tasks: asyncio.Task) -> None:
        for task in tasks:
            task.cancel()
        # Chờ task dọn dẹp xong (đóng kết nối...) rồi mới trả về
        await asyncio.gather(*tasks, return_exceptions=True)

    def __on_done(self, task: asyncio.Task) -> None:
        self.__tasks.pop(task.get_name(), None)
        if not task.cancelled() and (error := task.exception()):
            Logger().error(f"[BackgroundTasks] Task '{task.get_name()}' died: {error!r}")
