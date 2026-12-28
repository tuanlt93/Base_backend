from threading import Event
from typing import Callable

from schedule import Scheduler

from utils.logger import Logger
from utils.worker import Worker
from .base_tasks import BaseTasks


class ScheduleTasks(BaseTasks):
    """Chạy các hàm đồng bộ mỗi phút một lần, tại giây thứ 30, trên một thread riêng."""

    def __init__(self) -> None:
        self.__stop_event = Event()

    def start_tasks(self, *funcs: Callable[[], None]) -> None:
        self.__stop_event.set()  # dừng lịch cũ nếu đang chạy
        self.__stop_event = Event()
        Worker(self.__run, args=(funcs, self.__stop_event), name="ScheduleTasks")

    async def stop_tasks(self) -> None:
        self.__stop_event.set()

    @staticmethod
    def __run(funcs: tuple[Callable[[], None], ...], stop_event: Event) -> None:
        scheduler = Scheduler()
        for func in funcs:
            scheduler.every().minute.at(":30").do(ScheduleTasks.__run_safe, func)
        while not stop_event.wait(1):
            scheduler.run_pending()

    @staticmethod
    def __run_safe(func: Callable[[], None]) -> None:
        try:
            func()
        except Exception as e:
            Logger().error(f"Scheduled task {func!r} failed: {e!r}")
