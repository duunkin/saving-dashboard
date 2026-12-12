from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from app.api.schemas.transaction_schema import (
    TransactionCreateRequest,
    TransactionResponse,
    TransactionUpdateRequest,
)
from app.core.dependencies import CurrentUser, TransactionServiceDep
from app.domain.entities.transaction import TransactionType
from app.domain.interfaces.transaction_repo import TransactionFilter

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post(
    "",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tạo giao dịch mới (tự đồng bộ số dư hũ nếu là nạp/rút)",
)
def create_transaction(
    payload: TransactionCreateRequest,
    current_user: CurrentUser,
    service: TransactionServiceDep,
) -> TransactionResponse:
    tx = service.create_transaction(
        user_id=current_user.uid,
        tx_type=payload.type,
        amount=payload.amount,
        category=payload.category,
        account=payload.account,
        budget_group=payload.budget_group,
        goal_id=payload.goal_id,
        note=payload.note,
        occurred_at=payload.occurred_at,
    )
    return TransactionResponse.from_domain(tx)


@router.get("", response_model=list[TransactionResponse], summary="Danh sách giao dịch")
def list_transactions(
    current_user: CurrentUser,
    service: TransactionServiceDep,
    tx_type: Annotated[TransactionType | None, Query(alias="type")] = None,
    category: Annotated[str | None, Query()] = None,
    goal_id: Annotated[str | None, Query()] = None,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[TransactionResponse]:
    filters = TransactionFilter(
        tx_type=tx_type,
        category=category,
        goal_id=goal_id,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
    )
    items = service.list_transactions(user_id=current_user.uid, filters=filters)
    return [TransactionResponse.from_domain(tx) for tx in items]


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
    summary="Chi tiết một giao dịch",
)
def get_transaction(
    transaction_id: str,
    current_user: CurrentUser,
    service: TransactionServiceDep,
) -> TransactionResponse:
    tx = service.get_transaction(user_id=current_user.uid, transaction_id=transaction_id)
    return TransactionResponse.from_domain(tx)


@router.patch(
    "/{transaction_id}",
    response_model=TransactionResponse,
    summary="Cập nhật giao dịch",
)
def update_transaction(
    transaction_id: str,
    payload: TransactionUpdateRequest,
    current_user: CurrentUser,
    service: TransactionServiceDep,
) -> TransactionResponse:
    tx = service.update_transaction(
        user_id=current_user.uid,
        transaction_id=transaction_id,
        tx_type=payload.type,
        amount=payload.amount,
        category=payload.category,
        account=payload.account,
        budget_group=payload.budget_group,
        goal_id=payload.goal_id,
        clear_goal_id=payload.clear_goal_id,
        note=payload.note,
        occurred_at=payload.occurred_at,
    )
    return TransactionResponse.from_domain(tx)


@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xóa giao dịch (tự hoàn số dư hũ nếu có)",
)
def delete_transaction(
    transaction_id: str,
    current_user: CurrentUser,
    service: TransactionServiceDep,
) -> Response:
    service.delete_transaction(user_id=current_user.uid, transaction_id=transaction_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)