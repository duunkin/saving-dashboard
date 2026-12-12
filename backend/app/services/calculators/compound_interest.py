from typing import Any

from app.domain.interfaces.calculator_strategy import (
    CalculationContext,
    ICalculatorStrategy,
)


class CompoundInterestStrategy(ICalculatorStrategy):
    name = "compound_interest"

    def calculate(self, ctx: CalculationContext) -> dict[str, Any]:
        months = max(1, ctx.years * 12)
        monthly_rate = (ctx.annual_rate_percent / 100.0) / 12.0

        balance = max(0.0, ctx.principal)
        pmt = max(0.0, ctx.monthly_contribution)
        total_contributed = round(balance + pmt * months, 2)

        yearly_schedule: list[dict[str, float | int]] = []
        for m in range(1, months + 1):
            balance = balance * (1.0 + monthly_rate) + pmt
            if m % 12 == 0 or m == months:
                yr = (m + 11) // 12
                contributed_so_far = round(max(0.0, ctx.principal) + pmt * m, 2)
                yearly_schedule.append(
                    {
                        "year": yr,
                        "projected_balance": round(balance, 2),
                        "total_contributed": contributed_so_far,
                        "estimated_interest": round(
                            max(0.0, balance - contributed_so_far), 2
                        ),
                    }
                )

        final_balance = round(balance, 2)
        return {
            "years": ctx.years,
            "annual_rate_percent": ctx.annual_rate_percent,
            "monthly_contribution": pmt,
            "total_contributed": total_contributed,
            "estimated_interest": round(max(0.0, final_balance - total_contributed), 2),
            "projected_balance": final_balance,
            "yearly_schedule": yearly_schedule,
        }