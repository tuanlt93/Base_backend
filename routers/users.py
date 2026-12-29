from fastapi import APIRouter, Depends

from routers.deps import CurrentUser, ReadSession, WriteSession, require_role
from schemas.role import RoleId
from schemas.user import UserCreate, UserOut
from services import user as user_service

router = APIRouter(
    prefix="/users",
    tags=["users"],
    # Áp dụng cho mọi endpoint trong router này
    dependencies=[Depends(require_role(RoleId.MANUFACTURER, RoleId.ADMIN))],
)


@router.post("", response_model=UserOut)
async def create_user(data: UserCreate, actor: CurrentUser, session: WriteSession):
    return await user_service.create_user(session, actor, data)


@router.get("/accounts")
async def get_accounts(session: ReadSession) -> list[UserOut]:
    return await user_service.list_users(session)


@router.post("/{user_id}/revoke-tokens", status_code=204)
async def revoke_tokens(user_id: int, actor: CurrentUser, session: WriteSession) -> None:
    """Buộc một user cấp dưới đăng xuất khỏi mọi thiết bị."""
    await user_service.revoke_tokens(session, actor, user_id)
