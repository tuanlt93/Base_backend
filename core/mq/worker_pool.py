# mq/worker_pool.py
import asyncio
from utils.pattern import Singleton
from utils.logger import Logger
from typing import Callable, Awaitable


class WorkerPool(metaclass=Singleton):
    def __init__(self, size: int = 5, max_queue: int = 1000):
        self.size = size
        # Đầy hàng đợi thì push() phải chờ, tránh tràn RAM khi quá tải
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=max_queue)
        self.workers = []

    # ----------------------------------------------------------------------
    async def start(self, handler: Callable[[any], Awaitable[None]]):
        Logger().info(f"Worker Pool started with {self.size} workers")

        for _ in range(self.size):
            worker = asyncio.create_task(self.__worker_loop(handler))
            self.workers.append(worker)

    async def stop(self):
        for _ in range(self.size):
            await self.queue.put(None)

        await asyncio.gather(*self.workers)
        Logger().info("Worker Pool stopped")

    # ----------------------------------------------------------------------
    async def push(self, data: any):
        await self.queue.put(data)

    async def __worker_loop(self, handler):
        while True:
            task = await self.queue.get()
            if task is None:
                break

            try:
                await handler(task)
            except Exception as e:
                Logger().error(f"Worker error: {e}")
