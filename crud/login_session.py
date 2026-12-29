from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from db_models.models import LoginSession, User


async def get_session_user(session: AsyncSession, session_id: str, now: int) -> User | None:
    """User của phiên đăng nhập, None nếu phiên đã bị thu hồi hoặc hết hạn."""
    stmt = (
        select(User)
        .join(LoginSession, LoginSession.user_id == User.id)
        .where(LoginSession.id == session_id, LoginSession.expires_at > now)
    )
    return await session.scalar(stmt)


async def delete_session(session: AsyncSession, session_id: str) -> None:
    await session.execute(delete(LoginSession).where(LoginSession.id == session_id))


async def delete_user_sessions(session: AsyncSession, user_id: int) -> None:
    await session.execute(delete(LoginSession).where(LoginSession.user_id == user_id))


async def delete_expired_sessions(session: AsyncSession, user_id: int, now: int) -> None:
    await session.execute(
        delete(LoginSession).where(LoginSession.user_id == user_id, LoginSession.expires_at <= now)
    )
