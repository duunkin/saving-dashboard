from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from enum import StrEnum

from app.core.exceptions import ValidationException


class GoalStatus(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


@dataclass
class SavingGoal:
    id: str
    user_id: str
    name: str
    target_amount: float
    current_amount: float = 0.0
    deadline: date | None = None
    category: str = "general"
    status: GoalStatus = GoalStatus.ACTIVE
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        self.category = self.category.strip() or "general"
        self.validate()

    def validate(self) -> None:
        if not self.name:
            raise ValidationException("Tên hũ tiết kiệm không được để trống.")
        if self.target_amount <= 0:
            raise ValidationException("Số tiền mục tiêu phải lớn hơn 0.")
        if self.current_amount < 0:
            raise ValidationException("Số dư hiện tại của hũ không được âm.")

    @property
    def progress_percent(self) -> float:
        if self.target_amount <= 0:
            return 0.0
        return round(min((self.current_amount / self.target_amount) * 100, 100.0), 2)

    @property
    def remaining_amount(self) -> float:
        return round(max(self.target_amount - self.current_amount, 0.0), 2)

    def apply_delta(self, delta: float) -> None:
        """Cộng (nạp) hoặc trừ (rút) số dư hũ và tự cập nhật trạng thái hoàn thành."""
        new_balance = round(self.current_amount + delta, 2)
        if new_balance < 0:
            raise ValidationException("Số dư trong hũ không đủ để thực hiện giao dịch này.")
        self.current_amount = new_balance
        self.refresh_status()
        self.updated_at = datetime.now(UTC)

    def refresh_status(self) -> None:
        if self.status == GoalStatus.ARCHIVED:
            return
        if self.current_amount >= self.target_amount:
            self.status = GoalStatus.COMPLETED
        else:
            self.status = GoalStatus.ACTIVE