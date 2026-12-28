from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core import cache, jwt_sec
from core.exceptions import ConflictError, ForbiddenError
from crud import user as crud_user
from db_models.models import User
from schemas.role import RoleId
from schemas.user import UserCreate, UserOut

CACHE_KEY_USERS = "users:list:v1"
CACHE_TTL = 60  # giây


async def create_user(session: AsyncSession, data: UserCreate) -> User:
    if data.role_id == RoleId.MANUFACTURER:
        raise ForbiddenError("Permission denied")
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
