from datetime import date, datetime

from pydantic import BaseModel, Field

from app.domain.entities.saving_goal import GoalStatus, SavingGoal


class GoalCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, examples=["Quỹ dự phòng khẩn cấp"])
    target_amount: float = Field(..., gt=0, examples=[50000000])
    deadline: date | None = Field(default=None, examples=["2027-06-30"])
    category: str = Field(default="general", max_length=50, examples=["emergency"])


class GoalUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    target_amount: float | None = Field(default=None, gt=0)
    deadline: date | None = None
    clear_deadline: bool = False
    category: str | None = Field(default=None, max_length=50)
    status: GoalStatus | None = None


class GoalResponse(BaseModel):
    id: str
    name: str
    target_amount: float
    current_amount: float
    remaining_amount: float
    progress_percent: float
    deadline: date | None
    category: str
    status: GoalStatus
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, goal: SavingGoal) -> "GoalResponse":
        return cls(
            id=goal.id,
            name=goal.name,
            target_amount=goal.target_amount,
            current_amount=goal.current_amount,
            remaining_amount=goal.remaining_amount,
            progress_percent=goal.progress_percent,
            deadline=goal.deadline,
            category=goal.category,
            status=goal.status,
            created_at=goal.created_at,
            updated_at=goal.updated_at,
        )