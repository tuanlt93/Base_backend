"""Dependency dùng chung cho các router."""
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.security.utils import get_authorization_scheme_param
from sqlalchemy.ext.asyncio import AsyncSession

from core import db, jwt_sec, rate_limiter
from core.exceptions import ForbiddenError, UnauthorizedError
from db_models.models import User
from schemas.role import RoleId
from services import auth as auth_service
from services.auth import Identity

ReadSession = Annotated[AsyncSession, Depends(db.get_read_session)]
WriteSession = Annotated[AsyncSession, Depends(db.get_write_session)]
BearerToken = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


async def limit_rate(request: Request) -> None:
    """Mỗi API dùng 1 token của user, hoặc của IP nếu chưa đăng nhập."""
    _, token = get_authorization_scheme_param(request.headers.get("Authorization"))
    try:
        key = f"user:{jwt_sec.decode_access_token(token).subject}"
    except UnauthorizedError:
        key = f"ip:{request.client.host if request.client else 'unknown'}"
    await rate_limiter.consume(key)


async def get_identity(token: BearerToken, session: ReadSession) -> Identity:
    return await auth_service.authenticate(session, token.credentials)


CurrentIdentity = Annotated[Identity, Depends(get_identity)]


async def get_current_user(identity: CurrentIdentity) -> User:
    return identity.user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*allowed: RoleId):
    async def check_role(user: CurrentUser) -> User:
        if user.role_id not in allowed:
            raise ForbiddenError("Permission denied")
        return user

    return check_role
