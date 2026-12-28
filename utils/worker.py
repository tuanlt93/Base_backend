from __future__ import annotations

from utils.logger import Logger
from threading import Thread
from typing import Callable
from functools import wraps
import traceback

class Worker(Thread):
    """Thread executing tasks from a given tasks queue"""
    def __init__(self, func: Callable, args=(), kwargs=None, name: str | None = None):
        super().__init__(name=name or getattr(func, "__name__", None), daemon=True)
        self.__logger = Logger()
        self.__func = func
        self.__args = args
        self.__kwargs = kwargs or {}
        self.__logger.info(f"Thread {self.name} started")
        self.start()
    
    def run(self):
        try:
            self.__func(*self.__args, **self.__kwargs)
        except Exception as e:
            if self.__logger:
                self.__logger.error(
                    f"[{self.__func}({self.__args}, {self.__kwargs})] "
                    f"Process died (Message: {e})\n"
                    f"Traceback: {traceback.format_exc()}"
                )
        finally:
            self.__logger.info(f"Thread {self.name} closed")

    @staticmethod
    def employ(func: Callable):
        @wraps(func)
        def inner(*args, **kwargs):
            return Worker(func, args=args, kwargs=kwargs)
        return inner


# # 1. Dùng như decorator (giống code cũ của bạn)
# @Worker.employ
# def heavy_task(x, y):
#     return x + y

# future = heavy_task(10, 20)