from fastapi.testclient import TestClient

from app.core.dependencies import get_auth_verifier
from app.core.exceptions import UnauthorizedException
from app.domain.interfaces.auth_verifier import AuthenticatedUser, IAuthVerifier
from app.main import create_app


class FakeAuthVerifier(IAuthVerifier):
    def verify_token(self, token: str) -> AuthenticatedUser:
        if token == "valid-test-token":
            return AuthenticatedUser(
                uid="user-test-123",
                email="tester@example.com",
                name="Test User",
                email_verified=True,
            )
        raise UnauthorizedException("Token giả lập không hợp lệ.")


def test_get_me_without_token_returns_401():
    app = create_app()
    app.dependency_overrides[get_auth_verifier] = lambda: FakeAuthVerifier()
    client = TestClient(app)

    response = client.get("/api/v1/me")
    assert response.status_code == 401
    assert response.json()["error_code"] == "UNAUTHORIZED"


def test_get_me_with_valid_token_returns_profile():
    app = create_app()
    app.dependency_overrides[get_auth_verifier] = lambda: FakeAuthVerifier()
    client = TestClient(app)

    response = client.get(
        "/api/v1/me",
        headers={"Authorization": "Bearer valid-test-token"},
    )
    assert response.status_code == 200
    assert response.json()["uid"] == "user-test-123"
    assert response.json()["email"] == "tester@example.com"