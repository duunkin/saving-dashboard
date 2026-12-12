from typing import Any

from google.cloud.firestore_v1 import Client as FirestoreClient

from app.domain.entities.budget import Budget
from app.domain.entities.transaction import BudgetGroup
from app.domain.interfaces.budget_repo import IBudgetRepository
from app.infrastructure.firebase.client import get_firestore_client


class FirestoreBudgetRepository(IBudgetRepository):
    def __init__(self, db: FirestoreClient | None = None) -> None:
        self._db = db or get_firestore_client()

    def _collection(self, user_id: str):
        return self._db.collection("users").document(user_id).collection("budgets")

    @staticmethod
    def _to_document(budget: Budget) -> dict[str, Any]:
        return {
            "user_id": budget.user_id,
            "category": budget.category,
            "monthly_limit": budget.monthly_limit,
            "budget_group": budget.budget_group.value,
            "month": budget.month,
            "created_at": budget.created_at,
            "updated_at": budget.updated_at,
        }

    @staticmethod
    def _from_document(doc_id: str, data: dict[str, Any]) -> Budget:
        return Budget(
            id=doc_id,
            user_id=data["user_id"],
            category=data["category"],
            monthly_limit=float(data["monthly_limit"]),
            budget_group=BudgetGroup(data.get("budget_group", BudgetGroup.NEEDS.value)),
            month=data.get("month", ""),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )

    def create(self, budget: Budget) -> Budget:
        self._collection(budget.user_id).document(budget.id).set(self._to_document(budget))
        return budget

    def get_by_id(self, user_id: str, budget_id: str) -> Budget | None:
        snap = self._collection(user_id).document(budget_id).get()
        if not snap.exists:
            return None
        return self._from_document(snap.id, snap.to_dict() or {})

    def list_by_user(self, user_id: str, month: str | None = None) -> list[Budget]:
        items = [
            self._from_document(doc.id, doc.to_dict() or {})
            for doc in self._collection(user_id).stream()
        ]
        if month:
            items = [b for b in items if b.month in ("", month)]
        return items

    def update(self, budget: Budget) -> Budget:
        self._collection(budget.user_id).document(budget.id).set(self._to_document(budget))
        return budget

    def delete(self, user_id: str, budget_id: str) -> None:
        self._collection(user_id).document(budget_id).delete()