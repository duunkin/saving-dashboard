# backend/app/api/v1/endpoints/dashboard.py
from typing import Annotated, Any

from fastapi import APIRouter, Query

from app.api.schemas.dashboard_schema import (
    CompoundSimulateRequest,
    DashboardSummaryResponse,
)
from app.core.dependencies import CurrentUser, DashboardServiceDep

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse,
    summary="Tổng hợp KPI, 50/30/20, Emergency Runway, Treemap & Ngân sách theo tháng",
)
def get_dashboard_summary(
    current_user: CurrentUser,
    service: DashboardServiceDep,
    month: Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}$")] = None,
    liquid_cash: Annotated[float | None, Query(ge=0)] = None,
) -> DashboardSummaryResponse:
    data = service.get_summary(
        user_id=current_user.uid,
        month=month,
        liquid_cash=liquid_cash,
    )
    return DashboardSummaryResponse(**data)


@router.post(
    "/simulate-compound",
    summary="Mô phỏng lãi kép theo chiến lược CompoundInterestStrategy",
)
def simulate_compound(
    payload: CompoundSimulateRequest,
    _current_user: CurrentUser,
    service: DashboardServiceDep,
) -> dict[str, Any]:
    return service.simulate_compound_interest(
        principal=payload.principal,
        monthly_contribution=payload.monthly_contribution,
        annual_rate_percent=payload.annual_rate_percent,
        years=payload.years,
    )