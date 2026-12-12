import pytest

from app.core.exceptions import NotFoundException, ValidationException
from app.domain.entities.saving_goal import GoalStatus
from app.domain.entities.transaction import BudgetGroup, TransactionType
from app.domain.interfaces.transaction_repo import TransactionFilter
from app.services.saving_goal_service import SavingGoalService
from app.services.transaction_service import TransactionService
from tests.fakes.in_memory_goal_repo import InMemorySavingGoalRepository
from tests.fakes.in_memory_transaction_repo import InMemoryTransactionRepository


def _build_services() -> tuple[SavingGoalService, TransactionService]:
    goal_repo = InMemorySavingGoalRepository()
    tx_repo = InMemoryTransactionRepository()
    return SavingGoalService(goal_repo), TransactionService(tx_repo, goal_repo)


def test_goal_deposit_updates_balance_and_marks_completed():
    goal_service, tx_service = _build_services()
    goal = goal_service.create_goal("user-1", "Mua tai nghe", target_amount=2_000_000)

    tx_service.create_transaction(
        user_id="user-1",
        tx_type=TransactionType.GOAL_DEPOSIT,
        amount=2_000_000,
        category="Tiết kiệm",
        budget_group=BudgetGroup.SAVINGS,
        goal_id=goal.id,
    )

    updated_goal = goal_service.get_goal("user-1", goal.id)
    assert updated_goal.current_amount == 2_000_000
    assert updated_goal.progress_percent == 100.0
    assert updated_goal.status == GoalStatus.COMPLETED


def test_goal_withdraw_fails_when_insufficient_balance():
    goal_service, tx_service = _build_services()
    goal = goal_service.create_goal("user-1", "Quỹ dự phòng", target_amount=10_000_000)

    with pytest.raises(ValidationException):
        tx_service.create_transaction(
            user_id="user-1",
            tx_type=TransactionType.GOAL_WITHDRAW,
            amount=500_000,
            category="Rút quỹ",
            goal_id=goal.id,
        )


def test_update_and_delete_deposit_reconciles_goal_balance():
    goal_service, tx_service = _build_services()
    goal = goal_service.create_goal("user-1", "Mua xe", target_amount=50_000_000)

    tx = tx_service.create_transaction(
        user_id="user-1",
        tx_type=TransactionType.GOAL_DEPOSIT,
        amount=1_000_000,
        category="Tiết kiệm",
        goal_id=goal.id,
    )

    # Sửa mức nạp từ 1 triệu lên 3 triệu -> số dư hũ phải tăng đúng 2 triệu ròng
    tx_service.update_transaction(user_id="user-1", transaction_id=tx.id, amount=3_000_000)
    assert goal_service.get_goal("user-1", goal.id).current_amount == 3_000_000

    # Xóa giao dịch nạp -> hoàn lại số dư về 0
    tx_service.delete_transaction(user_id="user-1", transaction_id=tx.id)
    assert goal_service.get_goal("user-1", goal.id).current_amount == 0.0


def test_goal_deposit_without_existing_goal_raises_not_found():
    _, tx_service = _build_services()
    with pytest.raises(NotFoundException):
        tx_service.create_transaction(
            user_id="user-1",
            tx_type=TransactionType.GOAL_DEPOSIT,
            amount=500_000,
            category="Tiết kiệm",
            goal_id="non-existent-goal",
        )


def test_list_transactions_filters_by_type_and_category():
    _, tx_service = _build_services()
    tx_service.create_transaction(
        user_id="user-1",
        tx_type=TransactionType.INCOME,
        amount=15_000_000,
        category="Lương",
    )
    tx_service.create_transaction(
        user_id="user-1",
        tx_type=TransactionType.EXPENSE,
        amount=120_000,
        category="Ăn uống",
        budget_group=BudgetGroup.NEEDS,
    )

    expenses = tx_service.list_transactions(
        user_id="user-1",
        filters=TransactionFilter(tx_type=TransactionType.EXPENSE, category="ăn uống"),
    )
    assert len(expenses) == 1
    assert expenses[0].amount == 120_000