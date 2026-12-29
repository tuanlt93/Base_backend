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

Trên Windows chỉ chạy 1 worker: uvicorn nhiều worker trên Windows làm một số request bị
treo. Muốn chạy nhiều worker thì dùng Linux hoặc Docker.

## Tài khoản và phân quyền

`manufacturer → admin → user`: mỗi cấp chỉ tạo tài khoản và thu hồi token của cấp dưới.

Chỉ có một tài khoản manufacturer, khai báo trong `services/bootstrap.py`. Mỗi lần khởi
động, DB được đưa về đúng tài khoản và mật khẩu trong code, các manufacturer khác bị khóa.

## Thu hồi token

| API | Tác dụng |
|---|---|
| `POST /auth/logout` | Thu hồi token của lần đăng nhập hiện tại |
| `POST /auth/logout-all` | Thu hồi token của mình trên mọi thiết bị |
| `POST /users/{id}/revoke-tokens` | Thu hồi mọi token của một user cấp dưới |

## Giới hạn request

Token bucket lưu trong Redis, dùng chung cho mọi worker, chỉnh ở `CFG_RATE_LIMIT`. Tính
theo user, hoặc theo IP nếu chưa đăng nhập. Hết token thì trả 429 kèm `Retry-After`.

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
