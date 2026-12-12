from typing import Any

from firebase_admin import firestore
from google.cloud.firestore_v1 import Client as FirestoreClient
from google.cloud.firestore_v1.base_query import FieldFilter

from app.domain.entities.transaction import (
    BudgetGroup,
    Transaction,
    TransactionType,
    ensure_utc,
)
from app.domain.interfaces.transaction_repo import (
    ITransactionRepository,
    TransactionFilter,
)
from app.infrastructure.firebase.client import get_firestore_client


class FirestoreTransactionRepository(ITransactionRepository):
    def __init__(self, db: FirestoreClient | None = None) -> None:
        self._db = db or get_firestore_client()

    def _collection(self, user_id: str):
        return self._db.collection("users").document(user_id).collection("transactions")

    @staticmethod
    def _to_document(tx: Transaction) -> dict[str, Any]:
        return {
            "user_id": tx.user_id,
            "type": tx.type.value,
            "amount": tx.amount,
            "category": tx.category,
            "account": tx.account,
            "budget_group": tx.budget_group.value if tx.budget_group else None,
            "goal_id": tx.goal_id,
            "note": tx.note,
            "occurred_at": tx.occurred_at,
            "created_at": tx.created_at,
            "updated_at": tx.updated_at,
        }

    @staticmethod
    def _from_document(doc_id: str, data: dict[str, Any]) -> Transaction:
        raw_group = data.get("budget_group")
        return Transaction(
            id=doc_id,
            user_id=data["user_id"],
            type=TransactionType(data["type"]),
            amount=float(data["amount"]),
            category=data["category"],
            account=data.get("account", "Tiền mặt"),
            budget_group=BudgetGroup(raw_group) if raw_group else None,
            goal_id=data.get("goal_id"),
            note=data.get("note", ""),
            occurred_at=data["occurred_at"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )

    def create(self, transaction: Transaction) -> Transaction:
        self._collection(transaction.user_id).document(transaction.id).set(
            self._to_document(transaction)
        )
        return transaction

    def get_by_id(self, user_id: str, transaction_id: str) -> Transaction | None:
        snap = self._collection(user_id).document(transaction_id).get()
        if not snap.exists:
            return None
        return self._from_document(snap.id, snap.to_dict() or {})

    def list_by_user(
        self,
        user_id: str,
        filters: TransactionFilter | None = None,
    ) -> list[Transaction]:
        active_filters = filters or TransactionFilter()
        query = self._collection(user_id)

        if active_filters.date_from is not None:
            query = query.where(
                filter=FieldFilter("occurred_at", ">=", ensure_utc(active_filters.date_from))
            )
        if active_filters.date_to is not None:
            query = query.where(
                filter=FieldFilter("occurred_at", "<=", ensure_utc(active_filters.date_to))
            )

        query = query.order_by("occurred_at", direction=firestore.Query.DESCENDING)
        results: list[Transaction] = []

        for doc in query.stream():
            tx = self._from_document(doc.id, doc.to_dict() or {})
            if active_filters.tx_type and tx.type != active_filters.tx_type:
                continue
            if active_filters.category and tx.category.lower() != active_filters.category.lower():
                continue
            if active_filters.goal_id and tx.goal_id != active_filters.goal_id:
                continue
            results.append(tx)
            if len(results) >= active_filters.limit:
                break

        return results

    def update(self, transaction: Transaction) -> Transaction:
        self._collection(transaction.user_id).document(transaction.id).set(
            self._to_document(transaction)
        )
        return transaction

    def delete(self, user_id: str, transaction_id: str) -> None:
        self._collection(user_id).document(transaction_id).delete()