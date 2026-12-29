from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core import cache, jwt_sec
from core.exceptions import ConflictError, ForbiddenError, NotFoundError
from crud import user as crud_user
from db_models.models import User
from schemas.user import UserCreate, UserOut
from services import auth as auth_service

CACHE_KEY_USERS = "users:list:v1"
CACHE_TTL = 60  # giây


async def create_user(session: AsyncSession, actor: User, data: UserCreate) -> User:
    _require_higher_role(actor, data.role_id)
    if await crud_user.get_user_by_email(session, data.email):
        raise ConflictError("Email exists")
    await session.close()  # trả kết nối về pool trước khi chờ bcrypt

    user = User(
        email=data.email,
        full_name=data.full_name,
        hashed_password=await jwt_sec.hash_password(data.password),
        role_id=data.role_id,
    )
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:  # request khác vừa tạo cùng email
        raise ConflictError("Email exists") from None

    await cache.delete(CACHE_KEY_USERS)
    return user


async def list_users(session: AsyncSession) -> list[UserOut]:
    cached = await cache.get(CACHE_KEY_USERS)
    if cached is not None:
        return [UserOut.model_validate(u) for u in cached]

    users = [UserOut.model_validate(u) for u in await crud_user.get_users(session)]
    await cache.set(CACHE_KEY_USERS, [u.model_dump() for u in users], ttl=CACHE_TTL)
    return users


async def revoke_tokens(session: AsyncSession, actor: User, user_id: int) -> None:
    target = await session.get(User, user_id)
    if target is None:
        raise NotFoundError("User not found")
    _require_higher_role(actor, target.role_id)
    await auth_service.revoke_all(session, target.id)


def _require_higher_role(actor: User, role_id: int) -> None:
    """Quyền đi từ trên xuống: chỉ thao tác được với cấp thấp hơn mình."""
    if actor.role_id >= role_id:
        raise ForbiddenError("Permission denied")
