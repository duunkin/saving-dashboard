from datetime import UTC, datetime
from typing import Any

from firebase_admin import firestore
from google.cloud.firestore_v1 import Client as FirestoreClient

from app.domain.interfaces.monthly_summary_repo import (
    IMonthlySummaryRepository,
    MonthlySummary,
)
from app.infrastructure.firebase.client import get_firestore_client


class FirestoreMonthlySummaryRepository(IMonthlySummaryRepository):
    def __init__(self, db: FirestoreClient | None = None) -> None:
        self._db = db or get_firestore_client()

    def _collection(self, user_id: str):
        return (
            self._db.collection("users")
            .document(user_id)
            .collection("monthly_summaries")
        )

    @staticmethod
    def _from_document(doc_id: str, data: dict[str, Any]) -> MonthlySummary:
        return MonthlySummary(
            month=data.get("month", doc_id),
            total_income=float(data.get("total_income", 0.0)),
            total_expense=float(data.get("total_expense", 0.0)),
            goal_deposits=float(data.get("goal_deposits", 0.0)),
            goal_withdrawals=float(data.get("goal_withdrawals", 0.0)),
            by_category={k: float(v) for k, v in (data.get("by_category") or {}).items()},
            by_budget_group={
                k: float(v) for k, v in (data.get("by_budget_group") or {}).items()
            },
            tx_count=int(data.get("tx_count", 0)),
            updated_at=data.get("updated_at", datetime.now(UTC)),
        )

    @staticmethod
    def _to_document(summary: MonthlySummary) -> dict[str, Any]:
        return {
            "month": summary.month,
            "total_income": summary.total_income,
            "total_expense": summary.total_expense,
            "goal_deposits": summary.goal_deposits,
            "goal_withdrawals": summary.goal_withdrawals,
            "by_category": summary.by_category,
            "by_budget_group": summary.by_budget_group,
            "tx_count": summary.tx_count,
            "updated_at": summary.updated_at,
        }

    def get_by_month(self, user_id: str, month: str) -> MonthlySummary | None:
        snap = self._collection(user_id).document(month).get()
        if not snap.exists:
            return None
        return self._from_document(snap.id, snap.to_dict() or {})

    def list_recent_months(self, user_id: str, limit: int = 6) -> list[MonthlySummary]:
        query = (
            self._collection(user_id)
            .order_by("month", direction=firestore.Query.DESCENDING)
            .limit(limit)
        )
        items = [self._from_document(doc.id, doc.to_dict() or {}) for doc in query.stream()]
        items.sort(key=lambda item: item.month)
        return items

    def upsert(self, user_id: str, summary: MonthlySummary) -> MonthlySummary:
        self._collection(user_id).document(summary.month).set(self._to_document(summary))
        return summary