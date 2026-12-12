from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from app.domain.entities.transaction import Transaction, TransactionType


@dataclass(frozen=True)
class TransactionFilter:
    tx_type: TransactionType | None = None
    category: str | None = None
    goal_id: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    limit: int = 100


class ITransactionRepository(ABC):
    @abstractmethod
    def create(self, transaction: Transaction) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, user_id: str, transaction_id: str) -> Transaction | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(
        self,
        user_id: str,
        filters: TransactionFilter | None = None,
    ) -> list[Transaction]:
        raise NotImplementedError

    @abstractmethod
    def update(self, transaction: Transaction) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def delete(self, user_id: str, transaction_id: str) -> None:
        raise NotImplementedError