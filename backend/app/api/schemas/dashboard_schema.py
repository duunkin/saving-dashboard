# backend/app/api/schemas/dashboard_schema.py
from typing import Any

from pydantic import BaseModel, Field


class CompoundSimulateRequest(BaseModel):
    principal: float = Field(default=0.0, ge=0, examples=[10000000])
    monthly_contribution: float = Field(default=2000000.0, ge=0, examples=[3000000])
    annual_rate_percent: float = Field(default=7.0, ge=0, le=50, examples=[7.5])
    years: int = Field(default=5, ge=1, le=50, examples=[5])


class DashboardSummaryResponse(BaseModel):
    month: str
    kpis: dict[str, float]
    rule_50_30_20: dict[str, Any]
    emergency_runway: dict[str, Any]
    expense_treemap: list[dict[str, Any]]
    budget_status: list[dict[str, Any]]
    monthly_trend: list[dict[str, Any]]