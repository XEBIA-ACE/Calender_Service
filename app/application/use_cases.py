"""Application-layer use cases for the Calendar Integration Service."""

import logging
from typing import List

from app.domain.models import CalendarToken, LeaveDate, SyncStatus
from app.domain.ports import CalendarPort, LeaveDateRepositoryPort, TokenRepositoryPort

logger = logging.getLogger(__name__)


class SyncLeaveUseCase:
    """Sync a leave date to the employee's external calendar."""

    def __init__(
        self,
        calendar: CalendarPort,
        token_repo: TokenRepositoryPort,
        leave_repo: LeaveDateRepositoryPort,
    ) -> None:
        self._calendar = calendar
        self._token_repo = token_repo
        self._leave_repo = leave_repo

    def execute(self, leave: LeaveDate) -> LeaveDate:
        """Sync *leave* to the external calendar and persist the result."""
        token = self._token_repo.find_by_employee(leave.employee_id)
        if token is None:
            logger.warning(
                "No calendar token found for employee %s; skipping sync.",
                leave.employee_id,
            )
            leave.sync_status = SyncStatus.FAILED
            self._leave_repo.save(leave)
            return leave

        try:
            if leave.calendar_event_id:
                self._calendar.update_event(token, leave)
            else:
                event_id = self._calendar.create_event(token, leave)
                leave.calendar_event_id = event_id

            leave.sync_status = SyncStatus.SYNCED
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to sync leave for employee %s: %s", leave.employee_id, exc)
            leave.sync_status = SyncStatus.FAILED

        self._leave_repo.save(leave)
        return leave


class AuthorizeCalendarUseCase:
    """Store or refresh an OAuth token for a given employee."""

    def __init__(self, token_repo: TokenRepositoryPort) -> None:
        self._token_repo = token_repo

    def execute(self, token: CalendarToken) -> None:
        """Persist *token* so future syncs can use it."""
        self._token_repo.save(token)
        logger.info("Calendar token saved for employee %s.", token.employee_id)


class RevokeCalendarUseCase:
    """Remove an OAuth token for a given employee."""

    def __init__(self, token_repo: TokenRepositoryPort) -> None:
        self._token_repo = token_repo

    def execute(self, employee_id: str) -> None:
        """Delete the token for *employee_id*."""
        self._token_repo.delete(employee_id)
        logger.info("Calendar token revoked for employee %s.", employee_id)
