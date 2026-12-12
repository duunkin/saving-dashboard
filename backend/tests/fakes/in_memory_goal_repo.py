from dataclasses import replace

from app.domain.entities.saving_goal import GoalStatus, SavingGoal
from app.domain.interfaces.saving_goal_repo import ISavingGoalRepository


class InMemorySavingGoalRepository(ISavingGoalRepository):
    def __init__(self) -> None:
        self._store: dict[tuple[str, str], SavingGoal] = {}

    def create(self, goal: SavingGoal) -> SavingGoal:
        self._store[(goal.user_id, goal.id)] = replace(goal)
        return replace(goal)

    def get_by_id(self, user_id: str, goal_id: str) -> SavingGoal | None:
        found = self._store.get((user_id, goal_id))
        return replace(found) if found else None

    def list_by_user(
        self,
        user_id: str,
        status: GoalStatus | None = None,
    ) -> list[SavingGoal]:
        items = [replace(g) for (uid, _), g in self._store.items() if uid == user_id]
        if status is not None:
            items = [g for g in items if g.status == status]
        items.sort(key=lambda g: g.created_at, reverse=True)
        return items

    def update(self, goal: SavingGoal) -> SavingGoal:
        self._store[(goal.user_id, goal.id)] = replace(goal)
        return replace(goal)

    def delete(self, user_id: str, goal_id: str) -> None:
        self._store.pop((user_id, goal_id), None)