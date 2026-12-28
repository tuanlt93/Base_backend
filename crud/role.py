from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db_models.models import Role


async def get_role_ids(session: AsyncSession) -> set[int]:
    return set(await session.scalars(select(Role.role_id)))
