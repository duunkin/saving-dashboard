from datetime import UTC, datetime
from typing import Any

from app.domain.entities.budget import Budget
from app.domain.entities.saving_goal import SavingGoal
from app.domain.interfaces.budget_repo import IBudgetRepository
from app.domain.interfaces.calculator_strategy import CalculationContext
from app.domain.interfaces.monthly_summary_repo import (
    IMonthlySummaryRepository,
    MonthlySummary,
)
from app.domain.interfaces.saving_goal_repo import ISavingGoalRepository
from app.domain.interfaces.transaction_repo import (
    ITransactionRepository,
    TransactionFilter,
)
from app.services.calculators.compound_interest import CompoundInterestStrategy
from app.services.calculators.emergency_runway import EmergencyRunwayStrategy
from app.services.calculators.rule_50_30_20 import Rule503020Strategy


class DashboardService:
    def __init__(
        self,
        summary_repo: IMonthlySummaryRepository,
        goal_repo: ISavingGoalRepository,
        budget_repo: IBudgetRepository,
        transaction_repo: ITransactionRepository | None = None,
        rule_50_30_20: Rule503020Strategy | None = None,
        emergency_runway: EmergencyRunwayStrategy | None = None,
        compound_interest: CompoundInterestStrategy | None = None,
    ) -> None:
        self._summary_repo = summary_repo
        self._goal_repo = goal_repo
        self._budget_repo = budget_repo
        self._transaction_repo = transaction_repo
        self._rule_50_30_20 = rule_50_30_20 or Rule503020Strategy()
        self._emergency_runway = emergency_runway or EmergencyRunwayStrategy()
        self._compound_interest = compound_interest or CompoundInterestStrategy()

    def _get_or_build_summary(self, user_id: str, month: str) -> MonthlySummary:
        """Ưu tiên đọc 1 doc monthly_summaries/{month}; nếu chưa có thì tổng hợp từ tx."""
        existing = self._summary_repo.get_by_month(user_id=user_id, month=month)
        if existing is not None:
            return existing

        summary = MonthlySummary(month=month)
        if self._transaction_repo is not None:
            all_tx = self._transaction_repo.list_by_user(
                user_id=user_id, filters=TransactionFilter(limit=500)
            )
            for tx in all_tx:
                if tx.occurred_at.strftime("%Y-%m") == month:
                    summary.apply_transaction(tx, sign=1)
            if summary.tx_count > 0:
                self._summary_repo.upsert(user_id=user_id, summary=summary)
        return summary

    @staticmethod
    def _build_budget_status(
        budgets: list[Budget], by_category: dict[str, float]
    ) -> list[dict[str, Any]]:
        lower_map = {k.lower(): v for k, v in by_category.items()}
        result: list[dict[str, Any]] = []
        for b in budgets:
            spent = round(float(lower_map.get(b.category.lower(), 0.0)), 2)
            usage_pct = (
                round((spent / b.monthly_limit) * 100, 1) if b.monthly_limit > 0 else 0.0
            )
            result.append(
                {
                    "id": b.id,
                    "category": b.category,
                    "budget_group": b.budget_group.value,
                    "monthly_limit": b.monthly_limit,
                    "spent": spent,
                    "remaining": round(b.monthly_limit - spent, 2),
                    "usage_percent": usage_pct,
                    "is_exceeded": spent > b.monthly_limit,
                }
            )
        return result

    def get_summary(
        self,
        user_id: str,
        month: str | None = None,
        liquid_cash: float | None = None,
    ) -> dict[str, Any]:
        target_month = month or datetime.now(UTC).strftime("%Y-%m")
        summary = self._get_or_build_summary(user_id=user_id, month=target_month)
        goals: list[SavingGoal] = self._goal_repo.list_by_user(user_id=user_id)
        budgets: list[Budget] = self._budget_repo.list_by_user(
            user_id=user_id, month=target_month
        )
        recent_months = self._summary_repo.list_recent_months(user_id=user_id, limit=6)

        total_in_goals = round(sum(g.current_amount for g in goals), 2)
        effective_cash = liquid_cash if liquid_cash is not None else total_in_goals
        essential_spent = float(summary.by_budget_group.get("needs", 0.0))

        ctx = CalculationContext(
            total_income=summary.total_income,
            total_expense=summary.total_expense,
            by_budget_group=summary.by_budget_group,
            liquid_cash=effective_cash,
            monthly_essential_expense=essential_spent,
        )

        expense_ratio = (
            round((summary.total_expense / summary.total_income) * 100, 1)
            if summary.total_income > 0
            else 0.0
        )

        treemap = [
            {"category": cat, "amount": round(amt, 2)}
            for cat, amt in sorted(
                summary.by_category.items(), key=lambda kv: kv[1], reverse=True
            )
        ]

        monthly_trend = [
            {
                "month": item.month,
                "income": item.total_income,
                "expense": item.total_expense,
                "net_savings": item.net_savings,
                "savings_rate": item.savings_rate_percent,
            }
            for item in recent_months
        ]

        return {
            "month": target_month,
            "kpis": {
                "total_income": summary.total_income,
                "total_expense": summary.total_expense,
                "net_savings": summary.net_savings,
                "savings_rate_percent": summary.savings_rate_percent,
                "expense_ratio_percent": expense_ratio,
                "total_in_goals": total_in_goals,
                "goal_deposits": summary.goal_deposits,
                "goal_withdrawals": summary.goal_withdrawals,
            },
            "rule_50_30_20": self._rule_50_30_20.calculate(ctx),
            "emergency_runway": self._emergency_runway.calculate(ctx),
            "expense_treemap": treemap,
            "budget_status": self._build_budget_status(budgets, summary.by_category),
            "monthly_trend": monthly_trend,
        }

    def simulate_compound_interest(
        self,
        *,
        principal: float,
        monthly_contribution: float,
        annual_rate_percent: float,
        years: int,
    ) -> dict[str, Any]:
        ctx = CalculationContext(
            principal=principal,
            monthly_contribution=monthly_contribution,
            annual_rate_percent=annual_rate_percent,
            years=years,
        )
        return self._compound_interest.calculate(ctx)