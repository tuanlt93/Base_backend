"""Chỉ chứa câu truy vấn. Commit, cache và luật nghiệp vụ nằm ở services."""
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db_models.models import User
from schemas.role import RoleId


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    return await session.scalar(select(User).where(User.email == email))


async def get_users(session: AsyncSession) -> Sequence[User]:
    """Tất cả user trừ manufacturer."""
    stmt = select(User).where(User.role_id != RoleId.MANUFACTURER).order_by(User.id)
    return (await session.scalars(stmt)).all()
