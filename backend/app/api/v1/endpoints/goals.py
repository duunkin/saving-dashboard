from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from app.api.schemas.goal_schema import (
    GoalCreateRequest,
    GoalResponse,
    GoalUpdateRequest,
)
from app.core.dependencies import CurrentUser, SavingGoalServiceDep
from app.domain.entities.saving_goal import GoalStatus

router = APIRouter(prefix="/goals", tags=["Saving Goals"])


@router.post(
    "",
    response_model=GoalResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tạo hũ tiết kiệm mới",
)
def create_goal(
    payload: GoalCreateRequest,
    current_user: CurrentUser,
    service: SavingGoalServiceDep,
) -> GoalResponse:
    goal = service.create_goal(
        user_id=current_user.uid,
        name=payload.name,
        target_amount=payload.target_amount,
        deadline=payload.deadline,
        category=payload.category,
    )
    return GoalResponse.from_domain(goal)


@router.get("", response_model=list[GoalResponse], summary="Danh sách hũ tiết kiệm")
def list_goals(
    current_user: CurrentUser,
    service: SavingGoalServiceDep,
    goal_status: Annotated[GoalStatus | None, Query(alias="status")] = None,
) -> list[GoalResponse]:
    goals = service.list_goals(user_id=current_user.uid, status=goal_status)
    return [GoalResponse.from_domain(goal) for goal in goals]


@router.get("/{goal_id}", response_model=GoalResponse, summary="Chi tiết một hũ tiết kiệm")
def get_goal(
    goal_id: str,
    current_user: CurrentUser,
    service: SavingGoalServiceDep,
) -> GoalResponse:
    goal = service.get_goal(user_id=current_user.uid, goal_id=goal_id)
    return GoalResponse.from_domain(goal)


@router.patch("/{goal_id}", response_model=GoalResponse, summary="Cập nhật hũ tiết kiệm")
def update_goal(
    goal_id: str,
    payload: GoalUpdateRequest,
    current_user: CurrentUser,
    service: SavingGoalServiceDep,
) -> GoalResponse:
    goal = service.update_goal(
        user_id=current_user.uid,
        goal_id=goal_id,
        name=payload.name,
        target_amount=payload.target_amount,
        deadline=payload.deadline,
        clear_deadline=payload.clear_deadline,
        category=payload.category,
        status=payload.status,
    )
    return GoalResponse.from_domain(goal)


@router.delete(
    "/{goal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xóa hũ tiết kiệm",
)
def delete_goal(
    goal_id: str,
    current_user: CurrentUser,
    service: SavingGoalServiceDep,
) -> Response:
    service.delete_goal(user_id=current_user.uid, goal_id=goal_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)