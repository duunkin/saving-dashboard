from firebase_admin import App
from firebase_admin import auth as firebase_auth

from app.core.exceptions import UnauthorizedException
from app.domain.interfaces.auth_verifier import AuthenticatedUser, IAuthVerifier
from app.infrastructure.firebase.client import get_firebase_app


class FirebaseAuthVerifier(IAuthVerifier):
    def __init__(self, app: App | None = None) -> None:
        self._app = app or get_firebase_app()

    def verify_token(self, token: str) -> AuthenticatedUser:
        if not token or not token.strip():
            raise UnauthorizedException("Thiếu token xác thực.")

        try:
            decoded = firebase_auth.verify_id_token(token, app=self._app)
        except firebase_auth.ExpiredIdTokenError as exc:
            raise UnauthorizedException("Firebase ID Token đã hết hạn.") from exc
        except firebase_auth.RevokedIdTokenError as exc:
            raise UnauthorizedException("Phiên đăng nhập đã bị thu hồi.") from exc
        except firebase_auth.InvalidIdTokenError as exc:
            raise UnauthorizedException("Firebase ID Token không hợp lệ.") from exc
        except (firebase_auth.CertificateFetchError, ValueError) as exc:
            raise UnauthorizedException("Không thể xác thực Firebase ID Token.") from exc

        uid = decoded.get("uid")
        if not uid:
            raise UnauthorizedException("Token hợp lệ nhưng thiếu thông tin uid.")

        return AuthenticatedUser(
            uid=uid,
            email=decoded.get("email"),
            name=decoded.get("name"),
            picture=decoded.get("picture"),
            email_verified=bool(decoded.get("email_verified", False)),
        )