from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CalculationContext:
    total_income: float = 0.0
    total_expense: float = 0.0
    by_budget_group: dict[str, float] | None = None
    liquid_cash: float = 0.0
    monthly_essential_expense: float = 0.0
    principal: float = 0.0
    monthly_contribution: float = 0.0
    annual_rate_percent: float = 7.0
    years: int = 5


class ICalculatorStrategy(ABC):
    name: str

    @abstractmethod
    def calculate(self, ctx: CalculationContext) -> dict[str, Any]:
        raise NotImplementedError