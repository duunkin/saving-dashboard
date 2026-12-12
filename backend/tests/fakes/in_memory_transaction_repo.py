from dataclasses import replace

from app.domain.entities.transaction import Transaction, ensure_utc
from app.domain.interfaces.transaction_repo import (
    ITransactionRepository,
    TransactionFilter,
)


class InMemoryTransactionRepository(ITransactionRepository):
    def __init__(self) -> None:
        self._store: dict[tuple[str, str], Transaction] = {}

    def create(self, transaction: Transaction) -> Transaction:
        self._store[(transaction.user_id, transaction.id)] = replace(transaction)
        return replace(transaction)

    def get_by_id(self, user_id: str, transaction_id: str) -> Transaction | None:
        found = self._store.get((user_id, transaction_id))
        return replace(found) if found else None

    def list_by_user(
        self,
        user_id: str,
        filters: TransactionFilter | None = None,
    ) -> list[Transaction]:
        active = filters or TransactionFilter()
        items = [replace(tx) for (uid, _), tx in self._store.items() if uid == user_id]

        if active.tx_type is not None:
            items = [tx for tx in items if tx.type == active.tx_type]
        if active.category is not None:
            items = [tx for tx in items if tx.category.lower() == active.category.lower()]
        if active.goal_id is not None:
            items = [tx for tx in items if tx.goal_id == active.goal_id]
        if active.date_from is not None:
            date_from = ensure_utc(active.date_from)
            items = [tx for tx in items if tx.occurred_at >= date_from]
        if active.date_to is not None:
            date_to = ensure_utc(active.date_to)
            items = [tx for tx in items if tx.occurred_at <= date_to]

        items.sort(key=lambda tx: tx.occurred_at, reverse=True)
        return items[: active.limit]

    def update(self, transaction: Transaction) -> Transaction:
        self._store[(transaction.user_id, transaction.id)] = replace(transaction)
        return replace(transaction)

    def delete(self, user_id: str, transaction_id: str) -> None:
        self._store.pop((user_id, transaction_id), None)