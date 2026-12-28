from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from utils.paths import resource
from utils.pattern import Singleton

class LogLevel:
    DEBUG   = "DEBUG"
    INFO    = "INFO"
    WARNING = "WARNING"
    ERROR   = "ERROR"
    CRITICAL = "CRITICAL"

class Logger(metaclass=Singleton):
    def __init__(self, log_level: str = LogLevel.DEBUG, to_screen: bool = True, to_file: bool = True, log_dir: str = "logs"):
        self.__logger = logger
        # Xoá cấu hình mặc định của loguru
        self.__logger.remove()
    
        # 1. Console Handler (màu sắc giống ScreenFormatter của bạn)
        if to_screen and sys.stderr is not None:
            self.__logger.add(
                sys.stderr,
                level=log_level,
                format=(
                    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> - "
                    "<level>{level}</level> "
                    "[<cyan>{file.path}</cyan>:<cyan>{line}</cyan> - <cyan>{function}()</cyan>] -> "
                    "<level>{message}</level>"
                ),
                colorize=True,
            )
    
        # 2. File Handler (tạo file log theo từng ngày, tự động xoay file lúc 00:00)
        if to_file:
            log_path = Path(resource(log_dir)) / "app_{time:YYYY_MM_DD}.log"
            log_path.parent.mkdir(parents=True, exist_ok=True)

            self.__logger.add(
                str(log_path),
                level=log_level,
                format="[{time:YYYY-MM-DD HH:mm:ss.SSS} ({file.path}:{line} - {function}())] {level} -> {message}",
                rotation="00:00",      # Xoay file log sang file mới vào 00:00 hàng ngày
                retention="30 days",   # Giữ lại log trong 30 ngày
                compression="zip",     # Nén các file log cũ thành file .zip
                encoding="utf-8",
                enqueue=True,
            )

    def get_loguru(self):
        return self.__logger

    def debug(self, message: str):
        self.__logger.opt(depth=1).debug(message)

    def info(self, message: str):
        self.__logger.opt(depth=1).info(message)

    def warning(self, message: str):
        self.__logger.opt(depth=1).warning(message)

    def error(self, message: str):
        self.__logger.opt(depth=1).error(message)

    def critical(self, message: str):
        self.__logger.opt(depth=1).critical(message)
