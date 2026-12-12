from fastapi import APIRouter

from app.api.v1.endpoints import auth, budgets, dashboard, goals, transactions

api_v1_router = APIRouter()
api_v1_router.include_router(auth.router)
api_v1_router.include_router(goals.router)
api_v1_router.include_router(transactions.router)
api_v1_router.include_router(budgets.router)
api_v1_router.include_router(dashboard.router)