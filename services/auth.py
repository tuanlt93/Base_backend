from sqlalchemy.ext.asyncio import AsyncSession

from core import jwt_sec
from core.exceptions import UnauthorizedError
from crud.user import get_user_by_email
from db_models.models import User
from schemas.auth import TokenLogin, TokenRefresh


async def login(session: AsyncSession, email: str, password: str) -> TokenLogin:
    user = await get_user_by_email(session, email)
    await session.close()  # trả kết nối về pool trước khi chờ bcrypt
    if (
        user is None
        or not user.is_active
        or not await jwt_sec.verify_password(password, user.hashed_password)
    ):
        raise UnauthorizedError("Invalid credentials")

    return TokenLogin(
        access_token=jwt_sec.create_access_token(user.email),
        refresh_token=jwt_sec.create_refresh_token(user.email),
    )


async def refresh(session: AsyncSession, refresh_token: str) -> TokenRefresh:
    user = await _get_active_user(session, jwt_sec.decode_refresh_token(refresh_token))
    return TokenRefresh(access_token=jwt_sec.create_access_token(user.email))


async def authenticate(session: AsyncSession, access_token: str) -> User:
    return await _get_active_user(session, jwt_sec.decode_access_token(access_token))


async def _get_active_user(session: AsyncSession, email: str) -> User:
    user = await get_user_by_email(session, email)
    if user is None or not user.is_active:
        raise UnauthorizedError("User not found or inactive")
    return user
