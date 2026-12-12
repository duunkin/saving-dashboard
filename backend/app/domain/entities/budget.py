from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.core.exceptions import ValidationException
from app.domain.entities.transaction import BudgetGroup


@dataclass
class Budget:
    id: str
    user_id: str
    category: str
    monthly_limit: float
    budget_group: BudgetGroup = BudgetGroup.NEEDS
    month: str = ""  # Định dạng YYYY-MM; rỗng nghĩa là hạn mức mặc định áp dụng mọi tháng
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.category = self.category.strip()
        self.month = self.month.strip()
        self.validate()

    def validate(self) -> None:
        if not self.category:
            raise ValidationException("Danh mục ngân sách không được để trống.")
        if self.monthly_limit <= 0:
            raise ValidationException("Hạn mức ngân sách phải lớn hơn 0.")
        if self.month and (len(self.month) != 7 or self.month[4] != "-"):
            raise ValidationException("Tháng áp dụng phải theo định dạng YYYY-MM.")