from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum

from app.core.exceptions import ValidationException


class TransactionType(StrEnum):
    INCOME = "income"
    EXPENSE = "expense"
    GOAL_DEPOSIT = "goal_deposit"
    GOAL_WITHDRAW = "goal_withdraw"


class BudgetGroup(StrEnum):
    NEEDS = "needs"
    WANTS = "wants"
    SAVINGS = "savings"


def ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


@dataclass
class Transaction:
    id: str
    user_id: str
    type: TransactionType
    amount: float
    category: str
    occurred_at: datetime
    account: str = "Tiền mặt"
    budget_group: BudgetGroup | None = None
    goal_id: str | None = None
    note: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.category = self.category.strip()
        self.account = self.account.strip() or "Tiền mặt"
        self.note = self.note.strip()
        self.occurred_at = ensure_utc(self.occurred_at)
        self.created_at = ensure_utc(self.created_at)
        self.updated_at = ensure_utc(self.updated_at)
        self.validate()

    def validate(self) -> None:
        if self.amount <= 0:
            raise ValidationException("Số tiền giao dịch phải lớn hơn 0.")
        if not self.category:
            raise ValidationException("Danh mục giao dịch không được để trống.")
        if self.type in (TransactionType.GOAL_DEPOSIT, TransactionType.GOAL_WITHDRAW):
            if not self.goal_id:
                raise ValidationException("Giao dịch nạp/rút hũ bắt buộc phải có goal_id.")
        elif self.goal_id is not None:
            raise ValidationException("Chỉ giao dịch nạp/rút hũ mới được gắn goal_id.")

    def goal_delta(self) -> float:
        """Trả về mức biến động số dư tác động lên SavingGoal."""
        if self.type == TransactionType.GOAL_DEPOSIT:
            return self.amount
        if self.type == TransactionType.GOAL_WITHDRAW:
            return -self.amount
        return 0.0