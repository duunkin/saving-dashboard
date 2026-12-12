from abc import ABC, abstractmethod

from app.domain.entities.budget import Budget


class IBudgetRepository(ABC):
    @abstractmethod
    def create(self, budget: Budget) -> Budget:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, user_id: str, budget_id: str) -> Budget | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(self, user_id: str, month: str | None = None) -> list[Budget]:
        raise NotImplementedError

    @abstractmethod
    def update(self, budget: Budget) -> Budget:
        raise NotImplementedError

    @abstractmethod
    def delete(self, user_id: str, budget_id: str) -> None:
        raise NotImplementedError