from abc import ABC, abstractmethod

from app.domain.entities.saving_goal import GoalStatus, SavingGoal


class ISavingGoalRepository(ABC):
    @abstractmethod
    def create(self, goal: SavingGoal) -> SavingGoal:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, user_id: str, goal_id: str) -> SavingGoal | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(
        self,
        user_id: str,
        status: GoalStatus | None = None,
    ) -> list[SavingGoal]:
        raise NotImplementedError

    @abstractmethod
    def update(self, goal: SavingGoal) -> SavingGoal:
        raise NotImplementedError

    @abstractmethod
    def delete(self, user_id: str, goal_id: str) -> None:
        raise NotImplementedError