from abc import abstractmethod

from utils.pattern import SingletonABCMeta


class BaseSecurity(metaclass=SingletonABCMeta):

    @abstractmethod
    async def hash_password(self, password: str) -> str: ...

    @abstractmethod
    async def verify_password(self, password: str, hashed: str) -> bool: ...

    @abstractmethod
    def create_access_token(self, subject: str) -> str: ...

    @abstractmethod
    def create_refresh_token(self, subject: str) -> str: ...

    @abstractmethod
    def decode_access_token(self, token: str) -> str:
        """Trả về subject, raise UnauthorizedError nếu token không hợp lệ."""

    @abstractmethod
    def decode_refresh_token(self, token: str) -> str:
        """Trả về subject, raise UnauthorizedError nếu token không hợp lệ."""
