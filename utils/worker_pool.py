from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from functools import wraps
from typing import Callable
import traceback
from utils.logger import Logger


class WorkerPool:
    def __init__(self, max_workers: int = 16, thread_name_prefix: str = "Worker") -> None:
        self.__logger = Logger()
        self.__executor = ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix=thread_name_prefix,
        )
    
    def submit(self, func: Callable, *args, **kwargs) -> Future:
        """Gửi trực tiếp 1 hàm vào pool để chạy nền."""
        return self.__executor.submit(self.__run_safe, func, *args, **kwargs)

    def employ(self, func: Callable) -> Callable:
        """Decorator biến hàm bình thường thành hàm chạy nền trong pool."""
        @wraps(func)
        def inner(*args, **kwargs) -> Future:
            return self.submit(func, *args, **kwargs)
        return inner

    def __run_safe(self, func: Callable, *args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            self.__logger.error(
                f"[{func.__name__}({args}, {kwargs})] Process died (Message: {e})\n"
                f"Traceback: {traceback.format_exc()}"
            )

    def shutdown(self, wait: bool = True, cancel_futures: bool = False) -> None:
        """Đóng pool an toàn khi tắt ứng dụng."""
        self.__executor.shutdown(wait=wait, cancel_futures=cancel_futures)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.shutdown(wait=True)


# # 1. Khởi tạo 1 pool dùng chung
# pool = WorkerPool(max_workers=4)

# # 2. Dùng như decorator (giống code cũ của bạn)
# @pool.employ
# def heavy_task(x, y):
#     return x + y

# future = heavy_task(10, 20)

# # 3. Hoặc submit trực tiếp
# pool.submit(heavy_task, 1, 2)

# # 4. Khi chương trình kết thúc
# pool.shutdown(wait=True)