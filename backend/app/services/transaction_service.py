from datetime import UTC, datetime
from uuid import uuid4

from app.core.exceptions import NotFoundException
from app.domain.entities.transaction import BudgetGroup, Transaction, TransactionType
from app.domain.interfaces.monthly_summary_repo import (
    IMonthlySummaryRepository,
    MonthlySummary,
)
from app.domain.interfaces.saving_goal_repo import ISavingGoalRepository
from app.domain.interfaces.transaction_repo import (
    ITransactionRepository,
    TransactionFilter,
)


class TransactionService:
    def __init__(
            self,
            transaction_repo: ITransactionRepository,
            goal_repo: ISavingGoalRepository,
            summary_repo: IMonthlySummaryRepository | None = None,
    ) -> None:
        self._tx_repo = transaction_repo
        self._goal_repo = goal_repo
        self._summary_repo = summary_repo

    # Helper đồng bộ tổng hợp tháng:
    def _sync_summary(self, user_id: str, tx: Transaction, sign: int) -> None:
        if self._summary_repo is None:
            return
        month_key = tx.occurred_at.strftime("%Y-%m")
        summary = self._summary_repo.get_by_month(user_id=user_id, month=month_key) or MonthlySummary(
            month=month_key
        )
        summary.apply_transaction(tx, sign=sign)
        self._summary_repo.upsert(user_id=user_id, summary=summary)

    def create_transaction(
        self,
        user_id: str,
        tx_type: TransactionType,
        amount: float,
        category: str,
        occurred_at: datetime | None = None,
        account: str = "Tiền mặt",
        budget_group: BudgetGroup | None = None,
        goal_id: str | None = None,
        note: str = "",
    ) -> Transaction:
        now = datetime.now(UTC)
        tx = Transaction(
            id=str(uuid4()),
            user_id=user_id,
            type=tx_type,
            amount=round(amount, 2),
            category=category,
            account=account,
            budget_group=budget_group,
            goal_id=goal_id,
            note=note,
            occurred_at=occurred_at or now,
            created_at=now,
            updated_at=now,
        )

        delta = tx.goal_delta()
        if tx.goal_id and delta != 0:
            goal = self._goal_repo.get_by_id(user_id=user_id, goal_id=tx.goal_id)
            if goal is None:
                raise NotFoundException(f"Không tìm thấy hũ tiết kiệm với id '{tx.goal_id}'.")
            goal.apply_delta(delta)
            self._goal_repo.update(goal)

        return self._tx_repo.create(tx)

    def list_transactions(
        self,
        user_id: str,
        filters: TransactionFilter | None = None,
    ) -> list[Transaction]:
        return self._tx_repo.list_by_user(user_id=user_id, filters=filters)

    def get_transaction(self, user_id: str, transaction_id: str) -> Transaction:
        tx = self._tx_repo.get_by_id(user_id=user_id, transaction_id=transaction_id)
        if tx is None:
            raise NotFoundException(f"Không tìm thấy giao dịch với id '{transaction_id}'.")
        return tx

    def update_transaction(
        self,
        user_id: str,
        transaction_id: str,
        *,
        tx_type: TransactionType | None = None,
        amount: float | None = None,
        category: str | None = None,
        account: str | None = None,
        budget_group: BudgetGroup | None = None,
        goal_id: str | None = None,
        clear_goal_id: bool = False,
        note: str | None = None,
        occurred_at: datetime | None = None,
    ) -> Transaction:
        existing = self.get_transaction(user_id=user_id, transaction_id=transaction_id)

        next_goal_id = None if clear_goal_id else (
            goal_id if goal_id is not None else existing.goal_id
        )
        updated = Transaction(
            id=existing.id,
            user_id=existing.user_id,
            type=tx_type if tx_type is not None else existing.type,
            amount=round(amount, 2) if amount is not None else existing.amount,
            category=category if category is not None else existing.category,
            account=account if account is not None else existing.account,
            budget_group=budget_group if budget_group is not None else existing.budget_group,
            goal_id=next_goal_id,
            note=note if note is not None else existing.note,
            occurred_at=occurred_at if occurred_at is not None else existing.occurred_at,
            created_at=existing.created_at,
            updated_at=datetime.now(UTC),
        )

        self._reconcile_goal_balances(user_id=user_id, old_tx=existing, new_tx=updated)
        return self._tx_repo.update(updated)

    def delete_transaction(self, user_id: str, transaction_id: str) -> None:
        existing = self.get_transaction(user_id=user_id, transaction_id=transaction_id)
        delta = existing.goal_delta()
        if existing.goal_id and delta != 0:
            goal = self._goal_repo.get_by_id(user_id=user_id, goal_id=existing.goal_id)
            if goal is not None:
                goal.apply_delta(-delta)
                self._goal_repo.update(goal)

        self._tx_repo.delete(user_id=user_id, transaction_id=transaction_id)

    def _reconcile_goal_balances(
        self,
        user_id: str,
        old_tx: Transaction,
        new_tx: Transaction,
    ) -> None:
        old_delta = old_tx.goal_delta()
        new_delta = new_tx.goal_delta()

        # Trường hợp vẫn nằm trên cùng một hũ -> chỉ tính phần chênh lệch ròng
        if old_tx.goal_id and old_tx.goal_id == new_tx.goal_id:
            net_delta = round(new_delta - old_delta, 2)
            if net_delta != 0:
                goal = self._goal_repo.get_by_id(user_id=user_id, goal_id=new_tx.goal_id)
                if goal is None:
                    raise NotFoundException(
                        f"Không tìm thấy hũ tiết kiệm với id '{new_tx.goal_id}'."
                    )
                goal.apply_delta(net_delta)
                self._goal_repo.update(goal)
            return

        # Trường hợp đổi sang hũ khác hoặc đổi giữa Thu/Chi và Nạp/Rút hũ
        old_goal = None
        if old_tx.goal_id and old_delta != 0:
            old_goal = self._goal_repo.get_by_id(user_id=user_id, goal_id=old_tx.goal_id)
            if old_goal is not None:
                old_goal.apply_delta(-old_delta)

        new_goal = None
        if new_tx.goal_id and new_delta != 0:
            new_goal = self._goal_repo.get_by_id(user_id=user_id, goal_id=new_tx.goal_id)
            if new_goal is None:
                raise NotFoundException(f"Không tìm thấy hũ tiết kiệm với id '{new_tx.goal_id}'.")
            new_goal.apply_delta(new_delta)

        # Chỉ ghi xuống DB sau khi cả 2 bước validate số dư đều vượt qua
        if old_goal is not None:
            self._goal_repo.update(old_goal)
        if new_goal is not None:
            self._goal_repo.update(new_goal)