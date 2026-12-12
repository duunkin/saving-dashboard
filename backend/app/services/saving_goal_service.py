from datetime import UTC, date, datetime
from uuid import uuid4

from app.core.exceptions import NotFoundException
from app.domain.entities.saving_goal import GoalStatus, SavingGoal
from app.domain.interfaces.saving_goal_repo import ISavingGoalRepository


class SavingGoalService:
    def __init__(self, goal_repo: ISavingGoalRepository) -> None:
        self._goal_repo = goal_repo

    def create_goal(
        self,
        user_id: str,
        name: str,
        target_amount: float,
        deadline: date | None = None,
        category: str = "general",
    ) -> SavingGoal:
        now = datetime.now(UTC)
        goal = SavingGoal(
            id=str(uuid4()),
            user_id=user_id,
            name=name,
            target_amount=round(target_amount, 2),
            current_amount=0.0,
            deadline=deadline,
            category=category,
            status=GoalStatus.ACTIVE,
            created_at=now,
            updated_at=now,
        )
        return self._goal_repo.create(goal)

    def list_goals(
        self,
        user_id: str,
        status: GoalStatus | None = None,
    ) -> list[SavingGoal]:
        return self._goal_repo.list_by_user(user_id=user_id, status=status)

    def get_goal(self, user_id: str, goal_id: str) -> SavingGoal:
        goal = self._goal_repo.get_by_id(user_id=user_id, goal_id=goal_id)
        if goal is None:
            raise NotFoundException(f"Không tìm thấy hũ tiết kiệm với id '{goal_id}'.")
        return goal

    def update_goal(
        self,
        user_id: str,
        goal_id: str,
        *,
        name: str | None = None,
        target_amount: float | None = None,
        deadline: date | None = None,
        clear_deadline: bool = False,
        category: str | None = None,
        status: GoalStatus | None = None,
    ) -> SavingGoal:
        goal = self.get_goal(user_id=user_id, goal_id=goal_id)

        if name is not None:
            goal.name = name.strip()
        if target_amount is not None:
            goal.target_amount = round(target_amount, 2)
        if clear_deadline:
            goal.deadline = None
        elif deadline is not None:
            goal.deadline = deadline
        if category is not None:
            goal.category = category.strip() or "general"
        if status is not None:
            goal.status = status
        else:
            goal.refresh_status()

        goal.validate()
        goal.updated_at = datetime.now(UTC)
        return self._goal_repo.update(goal)

    def delete_goal(self, user_id: str, goal_id: str) -> None:
        self.get_goal(user_id=user_id, goal_id=goal_id)
        self._goal_repo.delete(user_id=user_id, goal_id=goal_id)