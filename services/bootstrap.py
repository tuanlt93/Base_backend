"""Dữ liệu mặc định. Chạy lại nhiều lần, hoặc từ nhiều worker cùng lúc, đều an toàn."""
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from core import db
from crud.role import get_role_ids
from crud.user import get_user_by_email
from db_models.models import Role, User
from schemas.role import RoleId
from utils.logger import Logger

# Tài khoản manufacturer duy nhất. Mỗi lần khởi động, DB được đưa về đúng giá trị ở đây,
# nên chỉ đổi được tài khoản hoặc mật khẩu bằng cách sửa code.
# Chỉ lưu hash để người đọc được code không biết mật khẩu. Tạo hash cho mật khẩu mới:
#   python -c "import bcrypt, getpass; print(bcrypt.hashpw(getpass.getpass().encode(), bcrypt.gensalt()).decode())"
MANUFACTURER_ACCOUNT = "dev@2026"
MANUFACTURER_PASSWORD_HASH = "$2b$12$SAvIR9EU9ZhxdoCG/des6eCGB5mCPXz3tjTVhHd22LKfeypfYBQZ6"


async def seed_defaults() -> None:
    await _seed_roles()
    await _seed_manufacturer()


async def _seed_roles() -> None:
    async with db.session() as session:
        existing = await get_role_ids(session)
    for role in RoleId:
        if role not in existing:
            await _insert(Role(role_id=role, name=role.name.lower()))


async def _seed_manufacturer() -> None:
    expected = {
        "hashed_password": MANUFACTURER_PASSWORD_HASH,
        "role_id": RoleId.MANUFACTURER,
        "is_active": True,
    }
    async with db.session() as session:
        user = await get_user_by_email(session, MANUFACTURER_ACCOUNT)
        if user is not None:
            for field, value in expected.items():
                setattr(user, field, value)

        # Khóa các manufacturer khác (ví dụ tài khoản mặc định cũ), không xóa dữ liệu
        result = await session.execute(
            update(User)
            .where(
                User.role_id == RoleId.MANUFACTURER,
                User.email != MANUFACTURER_ACCOUNT,
                User.is_active.is_(True),
            )
            .values(is_active=False)
        )
        await session.commit()

    if result.rowcount:
        Logger().warning(f"Disabled {result.rowcount} other manufacturer account(s)")
    if user is None:
        Logger().info("Creating default manufacturer account...")
        await _insert(User(email=MANUFACTURER_ACCOUNT, full_name="Manufacturer", **expected))


async def _insert(row: Role | User) -> None:
    async with db.session() as session:
        session.add(row)
        try:
            await session.commit()
        except IntegrityError:
            pass  # worker khác đã thêm trước
