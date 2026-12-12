from datetime import date
from typing import Any

from firebase_admin import firestore
from google.cloud.firestore_v1 import Client as FirestoreClient

from app.domain.entities.saving_goal import GoalStatus, SavingGoal
from app.domain.interfaces.saving_goal_repo import ISavingGoalRepository
from app.infrastructure.firebase.client import get_firestore_client


class FirestoreSavingGoalRepository(ISavingGoalRepository):
    def __init__(self, db: FirestoreClient | None = None) -> None:
        self._db = db or get_firestore_client()

    def _collection(self, user_id: str):
        return self._db.collection("users").document(user_id).collection("goals")

    @staticmethod
    def _to_document(goal: SavingGoal) -> dict[str, Any]:
        return {
            "user_id": goal.user_id,
            "name": goal.name,
            "target_amount": goal.target_amount,
            "current_amount": goal.current_amount,
            "deadline": goal.deadline.isoformat() if goal.deadline else None,
            "category": goal.category,
            "status": goal.status.value,
            "created_at": goal.created_at,
            "updated_at": goal.updated_at,
        }

    @staticmethod
    def _from_document(doc_id: str, data: dict[str, Any]) -> SavingGoal:
        raw_deadline = data.get("deadline")
        return SavingGoal(
            id=doc_id,
            user_id=data["user_id"],
            name=data["name"],
            target_amount=float(data["target_amount"]),
            current_amount=float(data.get("current_amount", 0.0)),
            deadline=date.fromisoformat(raw_deadline) if raw_deadline else None,
            category=data.get("category", "general"),
            status=GoalStatus(data.get("status", GoalStatus.ACTIVE.value)),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )

    def create(self, goal: SavingGoal) -> SavingGoal:
        self._collection(goal.user_id).document(goal.id).set(self._to_document(goal))
        return goal

    def get_by_id(self, user_id: str, goal_id: str) -> SavingGoal | None:
        snap = self._collection(user_id).document(goal_id).get()
        if not snap.exists:
            return None
        return self._from_document(snap.id, snap.to_dict() or {})

    def list_by_user(
        self,
        user_id: str,
        status: GoalStatus | None = None,
    ) -> list[SavingGoal]:
        query = self._collection(user_id).order_by(
            "created_at",
            direction=firestore.Query.DESCENDING,
        )
        goals = [self._from_document(doc.id, doc.to_dict() or {}) for doc in query.stream()]
        if status is not None:
            goals = [goal for goal in goals if goal.status == status]
        return goals

    def update(self, goal: SavingGoal) -> SavingGoal:
        self._collection(goal.user_id).document(goal.id).set(self._to_document(goal))
        return goal

    def delete(self, user_id: str, goal_id: str) -> None:
        self._collection(user_id).document(goal_id).delete()