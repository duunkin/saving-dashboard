from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class AuthenticatedUser:
    uid: str
    email: str | None = None
    name: str | None = None
    picture: str | None = None
    email_verified: bool = False


class IAuthVerifier(ABC):
    """Hợp đồng xác thực access/ID token thành thực thể người dùng."""

    @abstractmethod
    def verify_token(self, token: str) -> AuthenticatedUser:
        """Giải mã và kiểm tra token. Ném UnauthorizedException nếu không hợp lệ."""
        raise NotImplementedError