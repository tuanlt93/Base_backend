# Base_backend

FastAPI + SQLAlchemy async + Redis.

## Cấu trúc

```
main.py         Tạo app, vòng đời khởi động/tắt
config/         config.yaml (công khai), .env (bí mật, mẫu ở .env.example)
routers/        HTTP: nhận request, gọi service, trả response. deps.py chứa dependency dùng chung
services/       Luật nghiệp vụ, commit, cache. bootstrap.py tạo dữ liệu mặc định
crud/           Câu truy vấn DB
db_models/      Bảng SQLAlchemy
schemas/        Dữ liệu vào/ra (Pydantic), RoleId
core/           Hạ tầng: cache, database, mq, security, tasks, exceptions
utils/          Tiện ích không phụ thuộc nghiệp vụ
```

Chiều phụ thuộc: `routers → services → crud → db_models`. Service báo lỗi bằng các
lớp trong `core/exceptions.py`, việc đổi sang HTTP response nằm ở một chỗ duy nhất.

## Chạy

```
pip install -r requirements.txt
cp config/.env.example config/.env

uvicorn main:app --reload    # khi phát triển
python main.py               # chạy thật, theo CFG_SERVER trong config.yaml
```

Muốn có tài khoản manufacturer đầu tiên thì đặt `DEFAULT_ADMIN_EMAIL` và
`DEFAULT_ADMIN_PASSWORD` trong `.env`.

## Message queue

`subscribe()` chạy mãi nên cần chạy bằng `bg_tasks`, trong `lifespan` ở `main.py`:

```python
from core import bg_tasks, mq

async def on_msg(msg: str) -> None: ...

bg_tasks.start_tasks({"task1": mq.subscribe("test_topic", on_msg)})
```

- `RedisMQ` (Pub/Sub): mọi worker đều nhận mỗi tin, offline thì mất tin.
- `RedisStream`: mỗi tin do một worker xử lý, lỗi thì được giao lại.
- `KafkaMQ`, `MQTTMQ`: cần cài thêm thư viện, xem docstring.
