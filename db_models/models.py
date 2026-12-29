from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .base import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, unique=True, index=True)  # xem schemas.role.RoleId
    name = Column(String, unique=True, index=True)


class LoginSession(Base):
    """
    Mỗi lần đăng nhập là một dòng, id nằm trong token (claim "sid").
    Xóa dòng là thu hồi cả access token và refresh token của lần đăng nhập đó.
    """
    __tablename__ = "login_sessions"

    id = Column(String, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    expires_at = Column(Integer, nullable=False)  # Unix timestamp, giây


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, index=True)
    full_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)

    role_id = Column(Integer, ForeignKey("roles.role_id"))
    role = relationship("Role")
