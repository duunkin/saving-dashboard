from datetime import UTC, datetime

from app.domain.entities.transaction import BudgetGroup, TransactionType
from app.services.budget_service import BudgetService
from app.services.dashboard_service import DashboardService
from app.services.saving_goal_service import SavingGoalService
from app.services.transaction_service import TransactionService
from tests.fakes.in_memory_budget_repo import (
    InMemoryBudgetRepository,
    InMemoryMonthlySummaryRepository,
)
from tests.fakes.in_memory_goal_repo import InMemorySavingGoalRepository
from tests.fakes.in_memory_transaction_repo import InMemoryTransactionRepository


def test_dashboard_summary_uses_monthly_summary_and_strategies():
    goal_repo = InMemorySavingGoalRepository()
    tx_repo = InMemoryTransactionRepository()
    budget_repo = InMemoryBudgetRepository()
    summary_repo = InMemoryMonthlySummaryRepository()

    goal_service = SavingGoalService(goal_repo)
    budget_service = BudgetService(budget_repo)
    tx_service = TransactionService(tx_repo, goal_repo, summary_repo)
    dashboard_service = DashboardService(summary_repo, goal_repo, budget_repo, tx_repo)

    occurred = datetime(2026, 12, 10, tzinfo=UTC)
    goal = goal_service.create_goal("u1", "Quỹ khẩn cấp", target_amount=60_000_000)
    budget_service.create_budget("u1", "Ăn uống", monthly_limit=4_000_000, month="2026-12")

    tx_service.create_transaction(
        user_id="u1",
        tx_type=TransactionType.INCOME,
        amount=20_000_000,
        category="Lương",
        occurred_at=occurred,
    )
    tx_service.create_transaction(
        user_id="u1",
        tx_type=TransactionType.EXPENSE,
        amount=5_000_000,
        category="Ăn uống",
        budget_group=BudgetGroup.NEEDS,
        occurred_at=occurred,
    )
    tx_service.create_transaction(
        user_id="u1",
        tx_type=TransactionType.GOAL_DEPOSIT,
        amount=15_000_000,
        category="Tiết kiệm",
        budget_group=BudgetGroup.SAVINGS,
        goal_id=goal.id,
        occurred_at=occurred,
    )

    data = dashboard_service.get_summary(user_id="u1", month="2026-12")

    assert data["kpis"]["total_income"] == 20_000_000
    assert data["kpis"]["total_expense"] == 5_000_000
    assert data["kpis"]["net_savings"] == 15_000_000
    assert data["rule_50_30_20"]["actual_percent"]["needs"] == 25.0
    assert data["emergency_runway"]["runway_months"] == 3.0
    assert data["emergency_runway"]["status"] == "moderate"
    assert data["budget_status"][0]["is_exceeded"] is True


def test_compound_interest_simulation():
    dashboard_service = DashboardService(
        InMemoryMonthlySummaryRepository(),
        InMemorySavingGoalRepository(),
        InMemoryBudgetRepository(),
    )
    result = dashboard_service.simulate_compound_interest(
        principal=10_000_000,
        monthly_contribution=2_000_000,
        annual_rate_percent=7.0,
        years=3,
    )
    assert result["total_contributed"] == 82_000_000
    assert result["projected_balance"] > result["total_contributed"]
    assert len(result["yearly_schedule"]) == 3