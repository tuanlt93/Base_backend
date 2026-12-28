"""Dữ liệu mặc định. Chạy lại nhiều lần, hoặc từ nhiều worker cùng lúc, đều an toàn."""
from sqlalchemy.exc import IntegrityError

from config import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD
from core import db, jwt_sec
from crud.role import get_role_ids
from crud.user import get_user_by_email
from db_models.models import Role, User
from schemas.role import RoleId
from utils.logger import Logger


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
    if not (DEFAULT_ADMIN_EMAIL and DEFAULT_ADMIN_PASSWORD):
        return
    async with db.session() as session:
        if await get_user_by_email(session, DEFAULT_ADMIN_EMAIL):
            return
    Logger().info("Creating default manufacturer user...")
    await _insert(User(
        email=DEFAULT_ADMIN_EMAIL,
        full_name="Manufacturer",
        hashed_password=await jwt_sec.hash_password(DEFAULT_ADMIN_PASSWORD),
        role_id=RoleId.MANUFACTURER,
    ))


async def _insert(row: Role | User) -> None:
    async with db.session() as session:
        session.add(row)
        try:
            await session.commit()
        except IntegrityError:
            pass  # worker khác đã thêm trước
