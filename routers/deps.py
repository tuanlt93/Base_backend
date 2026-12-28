"""Dependency dùng chung cho các router."""
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core import db
from core.exceptions import ForbiddenError
from db_models.models import User
from schemas.role import RoleId
from services import auth as auth_service

ReadSession = Annotated[AsyncSession, Depends(db.get_read_session)]
WriteSession = Annotated[AsyncSession, Depends(db.get_write_session)]
BearerToken = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


async def get_current_user(token: BearerToken, session: ReadSession) -> User:
    return await auth_service.authenticate(session, token.credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*allowed: RoleId):
    async def check_role(user: CurrentUser) -> User:
        if user.role_id not in allowed:
            raise ForbiddenError("Permission denied")
        return user

    return check_role
