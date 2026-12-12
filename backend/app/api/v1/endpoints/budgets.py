# backend/app/api/v1/endpoints/budgets.py
from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from app.api.schemas.budget_schema import (
    BudgetCreateRequest,
    BudgetResponse,
    BudgetUpdateRequest,
)
from app.core.dependencies import BudgetServiceDep, CurrentUser

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.post(
    "",
    response_model=BudgetResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tạo hạn mức ngân sách",
)
def create_budget(
    payload: BudgetCreateRequest,
    current_user: CurrentUser,
    service: BudgetServiceDep,
) -> BudgetResponse:
    budget = service.create_budget(
        user_id=current_user.uid,
        category=payload.category,
        monthly_limit=payload.monthly_limit,
        budget_group=payload.budget_group,
        month=payload.month,
    )
    return BudgetResponse.from_domain(budget)


@router.get("", response_model=list[BudgetResponse], summary="Danh sách hạn mức ngân sách")
def list_budgets(
    current_user: CurrentUser,
    service: BudgetServiceDep,
    month: Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}$")] = None,
) -> list[BudgetResponse]:
    items = service.list_budgets(user_id=current_user.uid, month=month)
    return [BudgetResponse.from_domain(item) for item in items]


@router.patch("/{budget_id}", response_model=BudgetResponse, summary="Cập nhật hạn mức")
def update_budget(
    budget_id: str,
    payload: BudgetUpdateRequest,
    current_user: CurrentUser,
    service: BudgetServiceDep,
) -> BudgetResponse:
    budget = service.update_budget(
        user_id=current_user.uid,
        budget_id=budget_id,
        category=payload.category,
        monthly_limit=payload.monthly_limit,
        budget_group=payload.budget_group,
        month=payload.month,
    )
    return BudgetResponse.from_domain(budget)


@router.delete(
    "/{budget_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xóa hạn mức ngân sách",
)
def delete_budget(
    budget_id: str,
    current_user: CurrentUser,
    service: BudgetServiceDep,
) -> Response:
    service.delete_budget(user_id=current_user.uid, budget_id=budget_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)