# backend/app/api/schemas/budget_schema.py
from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.entities.budget import Budget
from app.domain.entities.transaction import BudgetGroup


class BudgetCreateRequest(BaseModel):
    category: str = Field(..., min_length=1, max_length=80, examples=["Ăn uống"])
    monthly_limit: float = Field(..., gt=0, examples=[4000000])
    budget_group: BudgetGroup = Field(default=BudgetGroup.NEEDS)
    month: str = Field(default="", max_length=7, examples=["2026-12"])


class BudgetUpdateRequest(BaseModel):
    category: str | None = Field(default=None, min_length=1, max_length=80)
    monthly_limit: float | None = Field(default=None, gt=0)
    budget_group: BudgetGroup | None = None
    month: str | None = Field(default=None, max_length=7)


class BudgetResponse(BaseModel):
    id: str
    category: str
    monthly_limit: float
    budget_group: BudgetGroup
    month: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, budget: Budget) -> "BudgetResponse":
        return cls(
            id=budget.id,
            category=budget.category,
            monthly_limit=budget.monthly_limit,
            budget_group=budget.budget_group,
            month=budget.month,
            created_at=budget.created_at,
            updated_at=budget.updated_at,
        )