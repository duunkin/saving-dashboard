from typing import Any

from app.domain.interfaces.calculator_strategy import (
    CalculationContext,
    ICalculatorStrategy,
)


class Rule503020Strategy(ICalculatorStrategy):
    name = "rule_50_30_20"

    def calculate(self, ctx: CalculationContext) -> dict[str, Any]:
        groups = ctx.by_budget_group or {}
        needs = round(float(groups.get("needs", 0.0)), 2)
        wants = round(float(groups.get("wants", 0.0)), 2)
        savings = round(float(groups.get("savings", 0.0)), 2)
        total_tracked = needs + wants + savings

        base = ctx.total_income if ctx.total_income > 0 else total_tracked
        ratio = lambda amt: round((amt / base) * 100, 1) if base > 0 else 0.0

        targets = {
            "needs": round(ctx.total_income * 0.50, 2),
            "wants": round(ctx.total_income * 0.30, 2),
            "savings": round(ctx.total_income * 0.20, 2),
        }
        actuals = {"needs": needs, "wants": wants, "savings": savings}
        actual_percent = {
            "needs": ratio(needs),
            "wants": ratio(wants),
            "savings": ratio(savings),
        }

        return {
            "actual": actuals,
            "actual_percent": actual_percent,
            "target_percent": {"needs": 50.0, "wants": 30.0, "savings": 20.0},
            "target_amount": targets,
            "over_target": {
                "needs": needs > targets["needs"] if ctx.total_income > 0 else False,
                "wants": wants > targets["wants"] if ctx.total_income > 0 else False,
                "savings_shortfall": savings < targets["savings"]
                if ctx.total_income > 0
                else False,
            },
        }