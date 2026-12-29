import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import jwt
from passlib.context import CryptContext

from config import ALGORITHM, CFG_SECURITY, CFG_TOKEN, SECRET_KEY
from core.exceptions import UnauthorizedError
from utils.time import add_days, add_minutes, now_utc
from .base_security import BaseSecurity, TokenData

_ACCESS = "access"
_REFRESH = "refresh"


class JWTSecurity(BaseSecurity):

    def __init__(self) -> None:
        # User dùng bcrypt; tài khoản manufacturer dùng mã SHA-256 trong config/manufacturer.py
        self.__pwd = CryptContext(schemes=["bcrypt", "pbkdf2_sha256"])
        # bcrypt tốn CPU: chạy ở pool riêng để không chặn event loop, và giới hạn
        # số luồng để các request khác vẫn còn CPU.
        self.__executor = ThreadPoolExecutor(
            max_workers=CFG_SECURITY["bcrypt_threads"],
            thread_name_prefix="bcrypt",
        )

    async def hash_password(self, password: str) -> str:
        return await self.__run(self.__pwd.hash, password)

    async def verify_password(self, password: str, hashed: str) -> bool:
        return await self.__run(self.__pwd.verify, password, hashed)

    def create_access_token(self, subject: str, session_id: str) -> str:
        expire = add_minutes(now_utc(), CFG_TOKEN["ACCESS_TOKEN_EXPIRE_MINUTES"])
        return self.__encode(subject, session_id, _ACCESS, expire)

    def create_refresh_token(self, subject: str, session_id: str) -> str:
        expire = add_days(now_utc(), CFG_TOKEN["REFRESH_TOKEN_EXPIRE_DAYS"])
        return self.__encode(subject, session_id, _REFRESH, expire)

    def decode_access_token(self, token: str) -> TokenData:
        return self.__decode(token, _ACCESS)

    def decode_refresh_token(self, token: str) -> TokenData:
        return self.__decode(token, _REFRESH)

    async def __run(self, func, *args):
        return await asyncio.get_running_loop().run_in_executor(self.__executor, func, *args)

    @staticmethod
    def __encode(subject: str, session_id: str, token_type: str, expire: datetime) -> str:
        payload = {"sub": subject, "sid": session_id, "type": token_type, "exp": expire}
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    @staticmethod
    def __decode(token: str, expected_type: str) -> TokenData:
        try:
            payload = jwt.decode(
                token, SECRET_KEY, algorithms=[ALGORITHM],
                options={"require": ["sub", "sid", "exp"]},
            )
        except jwt.InvalidTokenError:
            raise UnauthorizedError("Invalid token") from None
        if payload.get("type") != expected_type:
            raise UnauthorizedError("Invalid token")
        return TokenData(payload["sub"], payload["sid"])
