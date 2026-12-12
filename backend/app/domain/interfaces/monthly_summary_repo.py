from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.domain.entities.transaction import Transaction, TransactionType


@dataclass
class MonthlySummary:
    month: str  # YYYY-MM
    total_income: float = 0.0
    total_expense: float = 0.0
    goal_deposits: float = 0.0
    goal_withdrawals: float = 0.0
    by_category: dict[str, float] = field(default_factory=dict)
    by_budget_group: dict[str, float] = field(default_factory=dict)
    tx_count: int = 0
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @property
    def net_savings(self) -> float:
        return round(self.total_income - self.total_expense, 2)

    @property
    def savings_rate_percent(self) -> float:
        if self.total_income <= 0:
            return 0.0
        return round((self.net_savings / self.total_income) * 100, 2)

    def apply_transaction(self, tx: Transaction, sign: int = 1) -> None:
        """Cộng (sign=+1) hoặc hoàn tác (sign=-1) một giao dịch vào tổng hợp tháng."""
        delta = round(tx.amount * sign, 2)
        if tx.type == TransactionType.INCOME:
            self.total_income = round(max(0.0, self.total_income + delta), 2)
        elif tx.type == TransactionType.EXPENSE:
            self.total_expense = round(max(0.0, self.total_expense + delta), 2)
            cat_key = tx.category.strip()
            new_cat = round(max(0.0, self.by_category.get(cat_key, 0.0) + delta), 2)
            if new_cat == 0:
                self.by_category.pop(cat_key, None)
            else:
                self.by_category[cat_key] = new_cat

            if tx.budget_group is not None:
                grp_key = tx.budget_group.value
                new_grp = round(max(0.0, self.by_budget_group.get(grp_key, 0.0) + delta), 2)
                if new_grp == 0:
                    self.by_budget_group.pop(grp_key, None)
                else:
                    self.by_budget_group[grp_key] = new_grp
        elif tx.type == TransactionType.GOAL_DEPOSIT:
            self.goal_deposits = round(max(0.0, self.goal_deposits + delta), 2)
            new_sav = round(max(0.0, self.by_budget_group.get("savings", 0.0) + delta), 2)
            if new_sav == 0:
                self.by_budget_group.pop("savings", None)
            else:
                self.by_budget_group["savings"] = new_sav
        elif tx.type == TransactionType.GOAL_WITHDRAW:
            self.goal_withdrawals = round(max(0.0, self.goal_withdrawals + delta), 2)

        self.tx_count = max(0, self.tx_count + sign)
        self.updated_at = datetime.now(UTC)


class IMonthlySummaryRepository(ABC):
    @abstractmethod
    def get_by_month(self, user_id: str, month: str) -> MonthlySummary | None:
        raise NotImplementedError

    @abstractmethod
    def list_recent_months(self, user_id: str, limit: int = 6) -> list[MonthlySummary]:
        raise NotImplementedError

    @abstractmethod
    def upsert(self, user_id: str, summary: MonthlySummary) -> MonthlySummary:
        raise NotImplementedError