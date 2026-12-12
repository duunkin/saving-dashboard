from pydantic import BaseModel

from app.domain.interfaces.auth_verifier import AuthenticatedUser


class UserProfileResponse(BaseModel):
    uid: str
    email: str | None = None
    name: str | None = None
    picture: str | None = None
    email_verified: bool = False

    @classmethod
    def from_domain(cls, user: AuthenticatedUser) -> "UserProfileResponse":
        return cls(
            uid=user.uid,
            email=user.email,
            name=user.name,
            picture=user.picture,
            email_verified=user.email_verified,
        )