from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.entities.transaction import BudgetGroup, Transaction, TransactionType


class TransactionCreateRequest(BaseModel):
    type: TransactionType
    amount: float = Field(..., gt=0, examples=[2000000])
    category: str = Field(..., min_length=1, max_length=80, examples=["Tiết kiệm"])
    account: str = Field(default="Tiền mặt", min_length=1, max_length=80, examples=["Vietcombank"])
    budget_group: BudgetGroup | None = Field(default=None, examples=["savings"])
    goal_id: str | None = None
    note: str = Field(default="", max_length=500)
    occurred_at: datetime | None = None


class TransactionUpdateRequest(BaseModel):
    type: TransactionType | None = None
    amount: float | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    account: str | None = Field(default=None, min_length=1, max_length=80)
    budget_group: BudgetGroup | None = None
    goal_id: str | None = None
    clear_goal_id: bool = False
    note: str | None = Field(default=None, max_length=500)
    occurred_at: datetime | None = None


class TransactionResponse(BaseModel):
    id: str
    type: TransactionType
    amount: float
    category: str
    account: str
    budget_group: BudgetGroup | None
    goal_id: str | None
    note: str
    occurred_at: datetime
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, tx: Transaction) -> "TransactionResponse":
        return cls(
            id=tx.id,
            type=tx.type,
            amount=tx.amount,
            category=tx.category,
            account=tx.account,
            budget_group=tx.budget_group,
            goal_id=tx.goal_id,
            note=tx.note,
            occurred_at=tx.occurred_at,
            created_at=tx.created_at,
            updated_at=tx.updated_at,
        )