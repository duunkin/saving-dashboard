from datetime import date

import pytest

from app.core.exceptions import NotFoundException, ValidationException
from app.domain.entities.saving_goal import GoalStatus
from app.services.saving_goal_service import SavingGoalService
from tests.fakes.in_memory_goal_repo import InMemorySavingGoalRepository


def test_create_and_get_goal():
    service = SavingGoalService(InMemorySavingGoalRepository())
    created = service.create_goal(
        user_id="user-1",
        name="Quỹ khẩn cấp",
        target_amount=30_000_000,
        deadline=date(2027, 12, 31),
        category="emergency",
    )

    fetched = service.get_goal("user-1", created.id)
    assert fetched.name == "Quỹ khẩn cấp"
    assert fetched.current_amount == 0.0
    assert fetched.progress_percent == 0.0
    assert fetched.status == GoalStatus.ACTIVE


def test_create_goal_rejects_non_positive_target():
    service = SavingGoalService(InMemorySavingGoalRepository())
    with pytest.raises(ValidationException):
        service.create_goal(user_id="user-1", name="Hũ lỗi", target_amount=0)


def test_user_cannot_access_other_users_goal():
    service = SavingGoalService(InMemorySavingGoalRepository())
    goal = service.create_goal(user_id="user-1", name="Mua Laptop", target_amount=25_000_000)

    with pytest.raises(NotFoundException):
        service.get_goal(user_id="user-2", goal_id=goal.id)


def test_update_and_delete_goal():
    service = SavingGoalService(InMemorySavingGoalRepository())
    goal = service.create_goal(user_id="user-1", name="Du lịch", target_amount=10_000_000)

    updated = service.update_goal(
        user_id="user-1",
        goal_id=goal.id,
        name="Du lịch Nhật Bản",
        target_amount=20_000_000,
    )
    assert updated.name == "Du lịch Nhật Bản"
    assert updated.target_amount == 20_000_000

    service.delete_goal(user_id="user-1", goal_id=goal.id)
    with pytest.raises(NotFoundException):
        service.get_goal(user_id="user-1", goal_id=goal.id)