import time
import uuid
from typing import NamedTuple

from sqlalchemy.ext.asyncio import AsyncSession

from config import CFG_TOKEN
from core import jwt_sec
from core.exceptions import UnauthorizedError
from core.security.base_security import TokenData
from crud import login_session as crud_session
from crud.user import get_user_by_email
from db_models.models import LoginSession, User
from schemas.auth import TokenLogin, TokenRefresh

_SESSION_SECONDS = CFG_TOKEN["REFRESH_TOKEN_EXPIRE_DAYS"] * 24 * 3600


class Identity(NamedTuple):
    """Người đang gọi API và phiên đăng nhập họ dùng."""
    user: User
    session_id: str


async def login(session: AsyncSession, email: str, password: str) -> TokenLogin:
    user = await get_user_by_email(session, email)
    await session.close()  # trả kết nối về pool trước khi chờ bcrypt
    if (
        user is None
        or not user.is_active
        or not await jwt_sec.verify_password(password, user.hashed_password)
    ):
        raise UnauthorizedError("Invalid credentials")

    now = int(time.time())
    session_id = uuid.uuid4().hex
    await crud_session.delete_expired_sessions(session, user.id, now)
    session.add(LoginSession(id=session_id, user_id=user.id, expires_at=now + _SESSION_SECONDS))
    await session.commit()

    return TokenLogin(
        access_token=jwt_sec.create_access_token(user.email, session_id),
        refresh_token=jwt_sec.create_refresh_token(user.email, session_id),
    )


async def refresh(session: AsyncSession, refresh_token: str) -> TokenRefresh:
    user, session_id = await _identify(session, jwt_sec.decode_refresh_token(refresh_token))
    return TokenRefresh(access_token=jwt_sec.create_access_token(user.email, session_id))


async def authenticate(session: AsyncSession, access_token: str) -> Identity:
    return await _identify(session, jwt_sec.decode_access_token(access_token))


async def logout(session: AsyncSession, session_id: str) -> None:
    await crud_session.delete_session(session, session_id)
    await session.commit()


async def revoke_all(session: AsyncSession, user_id: int) -> None:
    """Thu hồi mọi token của user, trên mọi thiết bị."""
    await crud_session.delete_user_sessions(session, user_id)
    await session.commit()


async def _identify(session: AsyncSession, token: TokenData) -> Identity:
    user = await crud_session.get_session_user(session, token.session_id, int(time.time()))
    if user is None or not user.is_active:
        raise UnauthorizedError("Token revoked or user inactive")
    return Identity(user, token.session_id)
