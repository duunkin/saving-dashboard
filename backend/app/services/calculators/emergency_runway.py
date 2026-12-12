from typing import Any

from app.domain.interfaces.calculator_strategy import (
    CalculationContext,
    ICalculatorStrategy,
)


class EmergencyRunwayStrategy(ICalculatorStrategy):
    name = "emergency_runway"

    def calculate(self, ctx: CalculationContext) -> dict[str, Any]:
        essential = (
            ctx.monthly_essential_expense
            if ctx.monthly_essential_expense > 0
            else ctx.total_expense
        )
        if essential <= 0:
            months = 0.0
        else:
            months = round(max(ctx.liquid_cash, 0.0) / essential, 2)

        recommended_months = 6.0
        target_fund = round(essential * recommended_months, 2)

        if months >= recommended_months:
            status = "healthy"
        elif months >= 3.0:
            status = "moderate"
        else:
            status = "low"

        return {
            "runway_months": months,
            "recommended_months": recommended_months,
            "liquid_cash": round(max(ctx.liquid_cash, 0.0), 2),
            "monthly_essential_expense": round(essential, 2),
            "recommended_target": target_fund,
            "status": status,
        }