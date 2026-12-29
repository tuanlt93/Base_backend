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
tool/           Script tạo SECRET_KEY, mật khẩu manufacturer (chỉ có ở máy quản lý, không lên git)
utils/          Tiện ích không phụ thuộc nghiệp vụ
```

Chiều phụ thuộc: `routers → services → crud → db_models`. Service báo lỗi bằng các
lớp trong `core/exceptions.py`, việc đổi sang HTTP response nằm ở một chỗ duy nhất.

## Chạy

```
pip install -r requirements.txt
cp config/.env.example config/.env

# đặt SECRET_KEY trong config/.env: python -c "import secrets; print(secrets.token_hex(32))"
python main.py                       # dùng cho cả dev và chạy thật
```

App luôn chạy đúng 1 process, host và port lấy từ `CFG_SERVER`. Cần chịu tải hơn thì chạy
thêm container, mỗi container 1 process, dùng chung Redis và DB. SQLite không dùng chung
được giữa các container, nên phải chuyển sang DB server (ví dụ PostgreSQL) trước.

## Tài khoản và phân quyền

`manufacturer → admin → user`: mỗi cấp chỉ tạo tài khoản và thu hồi token của cấp dưới.

Chỉ có một tài khoản manufacturer, khai báo trong `config/manufacturer.py`. Mỗi lần khởi
động, DB được đưa về đúng tài khoản và mật khẩu trong code, các manufacturer khác bị khóa.
Đổi mật khẩu bằng `python tool/create_manufacturer_password.py` rồi khởi động lại app.

## Thu hồi token

| API | Tác dụng |
|---|---|
| `POST /auth/logout` | Thu hồi token của lần đăng nhập hiện tại |
| `POST /auth/logout-all` | Thu hồi token của mình trên mọi thiết bị |
| `POST /users/{id}/revoke-tokens` | Thu hồi mọi token của một user cấp dưới |

## Giới hạn request

Token bucket lưu trong Redis, dùng chung cho mọi container, chỉnh ở `CFG_RATE_LIMIT`. Tính
theo user, hoặc theo IP nếu chưa đăng nhập. Hết token thì trả 429 kèm `Retry-After`.

## Message queue

`subscribe()` chạy mãi nên cần chạy bằng `bg_tasks`, trong `lifespan` ở `main.py`:

```python
from core import bg_tasks, mq

async def on_msg(msg: str) -> None: ...

bg_tasks.start_tasks({"task1": mq.subscribe("test_topic", on_msg)})
```

- `RedisMQ` (Pub/Sub): mọi container đều nhận mỗi tin, offline thì mất tin.
- `RedisStream`: mỗi tin do một container xử lý, lỗi thì được giao lại.
- `KafkaMQ`, `MQTTMQ`: cần cài thêm thư viện, xem docstring.
