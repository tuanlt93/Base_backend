import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from config import CFG_SERVER
from core import bg_tasks, cache, db
from core.exceptions import register_exception_handlers
from routers import api_router
from services.bootstrap import seed_defaults
from utils.logger import LogLevel, Logger

Logger(log_level=LogLevel.INFO, to_screen=True, to_file=False)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await db.start_db()
    await seed_defaults()
    await cache.connect()
    # Đăng ký consumer chạy nền tại đây, xem mục "Message queue" trong Readme.md
    try:
        yield
    finally:
        await bg_tasks.stop_tasks()
        await cache.disconnect()
        await db.stop_db()


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app)
app.include_router(api_router)


def run() -> None:
    server = dict(CFG_SERVER)
    if sys.platform == "win32" and server.get("workers", 1) > 1:
        # Trên Windows, nhiều worker dùng chung một cổng làm một số request bị treo
        Logger().warning("Windows: running with 1 worker instead of the configured number")
        server["workers"] = 1
    uvicorn.run("main:app", **server)


if __name__ == "__main__":
    run()
