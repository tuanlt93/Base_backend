from pydantic import BaseModel, ConfigDict, EmailStr

from schemas.role import RoleId


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str | None
    password: str
    role_id: RoleId


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str | None
    is_active: bool
    role_id: int
