from __future__ import annotations

import multiprocessing
import traceback
from functools import wraps
from typing import Callable
import psutil

from utils.logger import Logger


def _run_in_process(func: Callable, args: tuple, kwargs: dict,
                    core_ids: list[int] | None, name: str) -> None:
    """Phải là hàm cấp module: Windows pickle target để gửi sang process con."""
    # Hàm gắn @HeavyWorker.employ được gửi dưới dạng wrapper, lấy lại hàm gốc
    func = getattr(func, "__heavy_func__", func)

    # Khởi tạo Logger bên trong process con để tránh lỗi pickle (trên Windows/macOS)
    logger = Logger()

    # Ghim process vào core CPU chỉ định (nếu có)
    if core_ids:
        try:
            p = psutil.Process()
            p.cpu_affinity(core_ids)
            logger.info(
                f"[{name}] PID={p.pid} pinned to CPU cores: {p.cpu_affinity()}"
            )
        except (AttributeError, NotImplementedError):
            logger.warning(
                f"[{name}] OS hiện tại không hỗ trợ cpu_affinity."
            )
        except Exception as e:
            logger.error(f"[{name}] Không thể set CPU affinity: {e}")

    # Chạy hàm chính và bắt lỗi
    logger.info(f"Process {name} started")
    try:
        func(*args, **kwargs)
    except Exception as e:
        logger.error(
            f"[{name}({args}, {kwargs})] "
            f"Process died (Message: {e})\n"
            f"Traceback: {traceback.format_exc()}"
        )
    finally:
        logger.info(f"Process {name} closed")


class HeavyWorker:
    """Chạy tác vụ nặng (CPU-bound) trên một Process riêng và ghim vào core CPU cụ thể."""

    def __init__(self, func: Callable, *, args: tuple = (), kwargs: dict | None = None, 
                 core_ids: list[int] | None = None, name: str | None = None, daemon: bool = True, ) -> None:
        self.__func = func
        self.__args = args
        self.__kwargs = kwargs or {}
        self.__core_ids = core_ids
        self.__name = name or getattr(func, "__name__", "HeavyWorker")
        self.__daemon = daemon
        self.__process: multiprocessing.Process | None = None

    def start(self) -> None:
        if self.__process is None or not self.__process.is_alive():
            self.__process = multiprocessing.Process(
                target=_run_in_process,
                args=(self.__func, self.__args, self.__kwargs, self.__core_ids, self.__name),
                name=self.__name,
                daemon=self.__daemon,
            )
            self.__process.start()

    def join(self, timeout: float | None = None) -> None:
        if self.__process is not None:
            self.__process.join(timeout=timeout)

    def stop(self, timeout: float = 2.0) -> None:
        if self.__process is not None and self.__process.is_alive():
            self.__process.terminate()
            self.__process.join(timeout=timeout)
            if self.__process.is_alive():
                self.__process.kill()

    def is_alive(self) -> bool:
        return self.__process is not None and self.__process.is_alive()

    @staticmethod
    def employ(core_ids: list[int] | None = None, name: str | None = None):
        """Decorator để biến hàm bình thường thành hàm chạy trên core riêng."""
        def decorator(func: Callable):
            @wraps(func)
            def inner(*args, **kwargs) -> HeavyWorker:
                worker = HeavyWorker(
                    inner,
                    args=args,
                    kwargs=kwargs,
                    core_ids=core_ids,
                    name=name,
                )
                worker.start()
                return worker
            inner.__heavy_func__ = func
            return inner
        return decorator



# Trong multiprocessing, mỗi process có vùng nhớ hoàn toàn tách biệt nhau. 
# Các kết nối như TCP/IP Socket, Database connection, Serial port (COM/USB), 
# hoặc RobotController thực chất là tài nguyên do hệ điều hành quản lý (File Descriptor / Handle). 
# Bạn không thể chia sẻ trực tiếp một object kết nối qua lại giữa các process giống như với Thread

# import multiprocessing

# @HeavyWorker.employ(core_ids=[3], name="VisionWorker")
# def process_image(frame_id: int):
#     print(f"Đang xử lý frame {frame_id} trên core 3...")

# def main():
#     # Chỉ có DUY NHẤT 1 kết nối ở main
#     conn = MyDeviceConnection(ip="192.168.1.10")
#     data_in = multiprocessing.Queue()
#     data_out = multiprocessing.Queue()

#     # Khởi chạy process con ghim core 2, KHÔNG truyền conn vào đây
#     worker = HeavyWorker(process_loop, args=(data_in, data_out), core_ids=[2])
#     worker.start()

#     while True:
#         raw_data = conn.read()       # Main đọc dữ liệu
#         data_in.put(raw_data)        # Đẩy sang process con xử lý
#         if not data_out.empty():
#             result = data_out.get()
#             conn.send(result)        # Main gửi kết quả đi
