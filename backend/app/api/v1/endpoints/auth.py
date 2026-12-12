from fastapi import APIRouter

from app.api.schemas.auth_schema import UserProfileResponse
from app.core.dependencies import CurrentUser

router = APIRouter(tags=["Auth"])


@router.get(
    "/me",
    response_model=UserProfileResponse,
    summary="Lấy thông tin user từ Firebase ID Token",
)
def get_me(current_user: CurrentUser) -> UserProfileResponse:
    return UserProfileResponse.from_domain(current_user)