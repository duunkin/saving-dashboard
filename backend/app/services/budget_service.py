from datetime import UTC, datetime
from uuid import uuid4

from app.core.exceptions import NotFoundException
from app.domain.entities.budget import Budget
from app.domain.entities.transaction import BudgetGroup
from app.domain.interfaces.budget_repo import IBudgetRepository


class BudgetService:
    def __init__(self, budget_repo: IBudgetRepository) -> None:
        self._budget_repo = budget_repo

    def create_budget(
        self,
        user_id: str,
        category: str,
        monthly_limit: float,
        budget_group: BudgetGroup = BudgetGroup.NEEDS,
        month: str = "",
    ) -> Budget:
        now = datetime.now(UTC)
        budget = Budget(
            id=str(uuid4()),
            user_id=user_id,
            category=category,
            monthly_limit=round(monthly_limit, 2),
            budget_group=budget_group,
            month=month,
            created_at=now,
            updated_at=now,
        )
        return self._budget_repo.create(budget)

    def list_budgets(self, user_id: str, month: str | None = None) -> list[Budget]:
        return self._budget_repo.list_by_user(user_id=user_id, month=month)

    def get_budget(self, user_id: str, budget_id: str) -> Budget:
        budget = self._budget_repo.get_by_id(user_id=user_id, budget_id=budget_id)
        if budget is None:
            raise NotFoundException(f"Không tìm thấy ngân sách với id '{budget_id}'.")
        return budget

    def update_budget(
        self,
        user_id: str,
        budget_id: str,
        *,
        category: str | None = None,
        monthly_limit: float | None = None,
        budget_group: BudgetGroup | None = None,
        month: str | None = None,
    ) -> Budget:
        budget = self.get_budget(user_id=user_id, budget_id=budget_id)
        if category is not None:
            budget.category = category.strip()
        if monthly_limit is not None:
            budget.monthly_limit = round(monthly_limit, 2)
        if budget_group is not None:
            budget.budget_group = budget_group
        if month is not None:
            budget.month = month.strip()

        budget.validate()
        budget.updated_at = datetime.now(UTC)
        return self._budget_repo.update(budget)

    def delete_budget(self, user_id: str, budget_id: str) -> None:
        self.get_budget(user_id=user_id, budget_id=budget_id)
        self._budget_repo.delete(user_id=user_id, budget_id=budget_id)