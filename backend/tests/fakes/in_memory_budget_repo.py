from dataclasses import replace

from app.domain.entities.budget import Budget
from app.domain.interfaces.budget_repo import IBudgetRepository
from app.domain.interfaces.monthly_summary_repo import (
    IMonthlySummaryRepository,
    MonthlySummary,
)


class InMemoryBudgetRepository(IBudgetRepository):
    def __init__(self) -> None:
        self._store: dict[tuple[str, str], Budget] = {}

    def create(self, budget: Budget) -> Budget:
        self._store[(budget.user_id, budget.id)] = replace(budget)
        return replace(budget)

    def get_by_id(self, user_id: str, budget_id: str) -> Budget | None:
        found = self._store.get((user_id, budget_id))
        return replace(found) if found else None

    def list_by_user(self, user_id: str, month: str | None = None) -> list[Budget]:
        items = [replace(b) for (uid, _), b in self._store.items() if uid == user_id]
        if month:
            items = [b for b in items if b.month in ("", month)]
        return items

    def update(self, budget: Budget) -> Budget:
        self._store[(budget.user_id, budget.id)] = replace(budget)
        return replace(budget)

    def delete(self, user_id: str, budget_id: str) -> None:
        self._store.pop((user_id, budget_id), None)


class InMemoryMonthlySummaryRepository(IMonthlySummaryRepository):
    def __init__(self) -> None:
        self._store: dict[tuple[str, str], MonthlySummary] = {}

    def get_by_month(self, user_id: str, month: str) -> MonthlySummary | None:
        found = self._store.get((user_id, month))
        if found is None:
            return None
        return MonthlySummary(
            month=found.month,
            total_income=found.total_income,
            total_expense=found.total_expense,
            goal_deposits=found.goal_deposits,
            goal_withdrawals=found.goal_withdrawals,
            by_category=dict(found.by_category),
            by_budget_group=dict(found.by_budget_group),
            tx_count=found.tx_count,
            updated_at=found.updated_at,
        )

    def list_recent_months(self, user_id: str, limit: int = 6) -> list[MonthlySummary]:
        items = [
            self.get_by_month(uid, m)
            for (uid, m) in self._store
            if uid == user_id
        ]
        valid = [item for item in items if item is not None]
        valid.sort(key=lambda item: item.month)
        return valid[-limit:]

    def upsert(self, user_id: str, summary: MonthlySummary) -> MonthlySummary:
        self._store[(user_id, summary.month)] = MonthlySummary(
            month=summary.month,
            total_income=summary.total_income,
            total_expense=summary.total_expense,
            goal_deposits=summary.goal_deposits,
            goal_withdrawals=summary.goal_withdrawals,
            by_category=dict(summary.by_category),
            by_budget_group=dict(summary.by_budget_group),
            tx_count=summary.tx_count,
            updated_at=summary.updated_at,
        )
        return summary