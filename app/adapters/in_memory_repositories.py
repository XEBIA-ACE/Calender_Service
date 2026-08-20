"""In-memory repository adapters — useful for testing and local development."""

from typing import Dict, List, Optional

from app.domain.models import CalendarToken, LeaveDate
from app.domain.ports import LeaveDateRepositoryPort, TokenRepositoryPort


class InMemoryTokenRepository(TokenRepositoryPort):
    """Volatile, in-process token store."""

    def __init__(self) -> None:
        self._store: Dict[str, CalendarToken] = {}

    def save(self, token: CalendarToken) -> None:
        self._store[token.employee_id] = token

    def find_by_employee(self, employee_id: str) -> Optional[CalendarToken]:
        return self._store.get(employee_id)

    def delete(self, employee_id: str) -> None:
        self._store.pop(employee_id, None)


class InMemoryLeaveDateRepository(LeaveDateRepositoryPort):
    """Volatile, in-process leave-date store keyed by (employee_id, start_date)."""

    def __init__(self) -> None:
        self._store: Dict[str, LeaveDate] = {}

    def save(self, leave: LeaveDate) -> None:
        key = f"{leave.employee_id}:{leave.start_date.isoformat()}"
        self._store[key] = leave

    def find_by_employee(self, employee_id: str) -> List[LeaveDate]:
        return [v for k, v in self._store.items() if k.startswith(f"{employee_id}:")]

    def find_by_id(self, leave_id: str) -> Optional[LeaveDate]:
        return self._store.get(leave_id)
