from fastapi import APIRouter

from routers.deps import CurrentIdentity, CurrentUser, ReadSession, WriteSession
from schemas.auth import LoginRequest, RefreshRequest, TokenLogin, TokenRefresh
from services import auth as auth_service

router = APIRouter(
    prefix="/auth", 
    tags=["auth"]
)


@router.post("/login")
async def login(data: LoginRequest, session: WriteSession) -> TokenLogin:
    return await auth_service.login(session, data.email, data.password)


@router.post("/refresh")
async def refresh_token(data: RefreshRequest, session: ReadSession) -> TokenRefresh:
    return await auth_service.refresh(session, data.refresh_token)


@router.post("/logout", status_code=204)
async def logout(identity: CurrentIdentity, session: WriteSession) -> None:
    """Thu hồi access token và refresh token của lần đăng nhập này."""
    await auth_service.logout(session, identity.session_id)


@router.post("/logout-all", status_code=204)
async def logout_all(user: CurrentUser, session: WriteSession) -> None:
    """Đăng xuất khỏi mọi thiết bị."""
    await auth_service.revoke_all(session, user.id)
