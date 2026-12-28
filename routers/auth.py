from fastapi import APIRouter

from routers.deps import ReadSession
from schemas.auth import LoginRequest, RefreshRequest, TokenLogin, TokenRefresh
from services import auth as auth_service

router = APIRouter(
    prefix="/auth", 
    tags=["auth"]
)


@router.post("/login")
async def login(data: LoginRequest, session: ReadSession) -> TokenLogin:
    return await auth_service.login(session, data.email, data.password)


@router.post("/refresh")
async def refresh_token(data: RefreshRequest, session: ReadSession) -> TokenRefresh:
    return await auth_service.refresh(session, data.refresh_token)
