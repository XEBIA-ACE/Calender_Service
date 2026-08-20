"""Port interfaces (abstract base classes) for the Calendar Integration Service.

These define the contracts that adapters must fulfil — no implementation lives here.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.models import CalendarToken, LeaveDate


class CalendarPort(ABC):
    """Outbound port: interact with an external calendar provider."""

    @abstractmethod
    def create_event(self, token: CalendarToken, leave: LeaveDate) -> str:
        """Create a calendar event and return the provider-assigned event ID."""

    @abstractmethod
    def update_event(self, token: CalendarToken, leave: LeaveDate) -> None:
        """Update an existing calendar event."""

    @abstractmethod
    def delete_event(self, token: CalendarToken, event_id: str) -> None:
        """Delete a calendar event by its provider-assigned ID."""


class TokenRepositoryPort(ABC):
    """Outbound port: persist and retrieve OAuth tokens."""

    @abstractmethod
    def save(self, token: CalendarToken) -> None:
        """Persist a token."""

    @abstractmethod
    def find_by_employee(self, employee_id: str) -> Optional[CalendarToken]:
        """Return the token for the given employee, or None."""

    @abstractmethod
    def delete(self, employee_id: str) -> None:
        """Remove the token for the given employee."""


class LeaveDateRepositoryPort(ABC):
    """Outbound port: persist and retrieve leave dates."""

    @abstractmethod
    def save(self, leave: LeaveDate) -> None:
        """Persist a leave date."""

    @abstractmethod
    def find_by_employee(self, employee_id: str) -> List[LeaveDate]:
        """Return all leave dates for the given employee."""

    @abstractmethod
    def find_by_id(self, leave_id: str) -> Optional[LeaveDate]:
        """Return a leave date by its ID, or None."""
