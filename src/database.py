from dataclasses import dataclass
from enum import Enum


class OperationType(Enum):
    SET = "set"
    UNSET = "unset"


@dataclass
class Operation:
    type: OperationType
    key: str
    value: str | None = None


class Database:
    def __init__(self):
        self._data: dict[str, str | None] = {}
        self.transactions: list[list[Operation]] = []
        self.current_transaction: list[Operation] | None = None

    def _apply_operation(self, op: Operation):
        if op.type == OperationType.SET:
            self._data[op.key] = op.value
        elif op.type == OperationType.UNSET:
            if op.key in self._data:
                del self._data[op.key]

    def set(self, key: str, value: str):
        if self.current_transaction is None:
            # Применяем операцию сразу, если транзакция не начата
            self._apply_operation(Operation(OperationType.SET, key, value))
        else:
            op = Operation(OperationType.SET, key, value)
            self.current_transaction.append(op)

    def get(self, key: str) -> str | None:
        if self.current_transaction is not None:
            # Если транзакция начата, ищем значение в транзакциях
            for op in reversed(self.current_transaction):
                if op.key == key:
                    return op.value if op.type == OperationType.SET else None
            for transaction in reversed(self.transactions):
                for op in reversed(transaction):
                    if op.key == key:
                        return op.value if op.type == OperationType.SET else None
        # Если транзакция не начата, ищем значение в основной базе данных
        return self._data.get(key)

    def unset(self, key: str):
        if self.current_transaction is None:
            self._apply_operation(Operation(OperationType.UNSET, key, None))
        else:
            op = Operation(OperationType.UNSET, key, None)
            self.current_transaction.append(op)

    def counts(self, value: str) -> int:
        return len(self.find(value))

    def find(self, value: str) -> list[str]:
        history = {k: v for k, v in self._data.items() if v == value}
        if self.current_transaction is None:
            return list(history.keys())
        else:
            all_operations: list[Operation] = []
            for transaction in self.transactions:
                all_operations.extend(transaction)
            all_operations.extend(self.current_transaction or [])
            for op in all_operations:
                if op.type == OperationType.UNSET:
                    history[op.key] = None
                else:
                    history[op.key] = op.value
        return [k for k, v in history.items() if v == value]

    def begin(self):
        if self.current_transaction is not None:
            self.transactions.append(self.current_transaction)
        self.current_transaction = []

    def rollback(self):
        if self.current_transaction is None:
            return

        if self.transactions:
            self.current_transaction = self.transactions.pop()
        else:
            self.current_transaction = None

    def commit(self):
        if self.current_transaction is None:
            return

        if self.transactions:
            parent_transaction = self.transactions.pop()
            parent_transaction.extend(self.current_transaction)
            self.current_transaction = parent_transaction
        else:
            for operation in self.current_transaction:
                self._apply_operation(operation)
            self.current_transaction = None
