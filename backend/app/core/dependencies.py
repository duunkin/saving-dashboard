from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import UnauthorizedException
from app.domain.interfaces.auth_verifier import AuthenticatedUser, IAuthVerifier
from app.domain.interfaces.budget_repo import IBudgetRepository
from app.domain.interfaces.monthly_summary_repo import IMonthlySummaryRepository
from app.domain.interfaces.saving_goal_repo import ISavingGoalRepository
from app.domain.interfaces.transaction_repo import ITransactionRepository
from app.infrastructure.firebase.firebase_auth import FirebaseAuthVerifier
from app.infrastructure.firebase.firestore_budget_repo import FirestoreBudgetRepository
from app.infrastructure.firebase.firestore_goal_repo import (
    FirestoreSavingGoalRepository,
)
from app.infrastructure.firebase.firestore_monthly_summary_repo import (
    FirestoreMonthlySummaryRepository,
)
from app.infrastructure.firebase.firestore_transaction_repo import (
    FirestoreTransactionRepository,
)
from app.services.budget_service import BudgetService
from app.services.dashboard_service import DashboardService
from app.services.saving_goal_service import SavingGoalService
from app.services.transaction_service import TransactionService

bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache
def get_auth_verifier() -> IAuthVerifier:
    return FirebaseAuthVerifier()


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    verifier: Annotated[IAuthVerifier, Depends(get_auth_verifier)],
) -> AuthenticatedUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedException("Thiếu header Authorization dạng Bearer <token>.")
    return verifier.verify_token(credentials.credentials)


@lru_cache
def get_goal_repository() -> ISavingGoalRepository:
    return FirestoreSavingGoalRepository()


@lru_cache
def get_transaction_repository() -> ITransactionRepository:
    return FirestoreTransactionRepository()


@lru_cache
def get_budget_repository() -> IBudgetRepository:
    return FirestoreBudgetRepository()


@lru_cache
def get_monthly_summary_repository() -> IMonthlySummaryRepository:
    return FirestoreMonthlySummaryRepository()


def get_saving_goal_service(
    goal_repo: Annotated[ISavingGoalRepository, Depends(get_goal_repository)],
) -> SavingGoalService:
    return SavingGoalService(goal_repo=goal_repo)


def get_transaction_service(
    tx_repo: Annotated[ITransactionRepository, Depends(get_transaction_repository)],
    goal_repo: Annotated[ISavingGoalRepository, Depends(get_goal_repository)],
    summary_repo: Annotated[
        IMonthlySummaryRepository, Depends(get_monthly_summary_repository)
    ],
) -> TransactionService:
    return TransactionService(
        transaction_repo=tx_repo, goal_repo=goal_repo, summary_repo=summary_repo
    )


def get_budget_service(
    budget_repo: Annotated[IBudgetRepository, Depends(get_budget_repository)],
) -> BudgetService:
    return BudgetService(budget_repo=budget_repo)


def get_dashboard_service(
    summary_repo: Annotated[
        IMonthlySummaryRepository, Depends(get_monthly_summary_repository)
    ],
    goal_repo: Annotated[ISavingGoalRepository, Depends(get_goal_repository)],
    budget_repo: Annotated[IBudgetRepository, Depends(get_budget_repository)],
    tx_repo: Annotated[ITransactionRepository, Depends(get_transaction_repository)],
) -> DashboardService:
    return DashboardService(
        summary_repo=summary_repo,
        goal_repo=goal_repo,
        budget_repo=budget_repo,
        transaction_repo=tx_repo,
    )


CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
SavingGoalServiceDep = Annotated[SavingGoalService, Depends(get_saving_goal_service)]
TransactionServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]
BudgetServiceDep = Annotated[BudgetService, Depends(get_budget_service)]
DashboardServiceDep = Annotated[DashboardService, Depends(get_dashboard_service)]