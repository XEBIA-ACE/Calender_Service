"""Tests for domain use cases using in-memory adapters."""

from datetime import date, datetime, timedelta

import pytest

from app.adapters.in_memory_repositories import (
    InMemoryLeaveDateRepository,
    InMemoryTokenRepository,
)
from app.application.use_cases import (
    AuthorizeCalendarUseCase,
    RevokeCalendarUseCase,
    SyncLeaveUseCase,
)
from app.domain.models import CalendarToken, LeaveDate, SyncStatus
from app.domain.ports import CalendarPort


# ---------------------------------------------------------------------------
# Stub calendar adapter
# ---------------------------------------------------------------------------

class StubCalendarAdapter(CalendarPort):
    """Minimal in-memory calendar stub for unit tests."""

    def __init__(self) -> None:
        self.events: dict = {}
        self._counter = 0

    def create_event(self, token: CalendarToken, leave: LeaveDate) -> str:
        self._counter += 1
        event_id = f"evt-{self._counter}"
        self.events[event_id] = leave
        return event_id

    def update_event(self, token: CalendarToken, leave: LeaveDate) -> None:
        if leave.calendar_event_id:
            self.events[leave.calendar_event_id] = leave

    def delete_event(self, token: CalendarToken, event_id: str) -> None:
        self.events.pop(event_id, None)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def token() -> CalendarToken:
    return CalendarToken(
        employee_id="emp-1",
        access_token="access-abc",
        refresh_token="refresh-xyz",
        token_expiry=datetime.utcnow() + timedelta(hours=1),
    )


@pytest.fixture()
def leave() -> LeaveDate:
    return LeaveDate(
        employee_id="emp-1",
        start_date=date(2024, 7, 1),
        end_date=date(2024, 7, 5),
        title="Annual Leave",
    )


@pytest.fixture()
def token_repo() -> InMemoryTokenRepository:
    return InMemoryTokenRepository()


@pytest.fixture()
def leave_repo() -> InMemoryLeaveDateRepository:
    return InMemoryLeaveDateRepository()


@pytest.fixture()
def calendar() -> StubCalendarAdapter:
    return StubCalendarAdapter()


# ---------------------------------------------------------------------------
# SyncLeaveUseCase tests
# ---------------------------------------------------------------------------

class TestSyncLeaveUseCase:
    def test_sync_creates_event_when_no_existing_event(
        self,
        token: CalendarToken,
        leave: LeaveDate,
        token_repo: InMemoryTokenRepository,
        leave_repo: InMemoryLeaveDateRepository,
        calendar: StubCalendarAdapter,
    ) -> None:
        token_repo.save(token)
        use_case = SyncLeaveUseCase(calendar, token_repo, leave_repo)
        result = use_case.execute(leave)

        assert result.sync_status == SyncStatus.SYNCED
        assert result.calendar_event_id is not None
        assert result.calendar_event_id in calendar.events

    def test_sync_fails_when_no_token(
        self,
        leave: LeaveDate,
        token_repo: InMemoryTokenRepository,
        leave_repo: InMemoryLeaveDateRepository,
        calendar: StubCalendarAdapter,
    ) -> None:
        use_case = SyncLeaveUseCase(calendar, token_repo, leave_repo)
        result = use_case.execute(leave)

        assert result.sync_status == SyncStatus.FAILED
        assert result.calendar_event_id is None

    def test_sync_updates_existing_event(
        self,
        token: CalendarToken,
        leave: LeaveDate,
        token_repo: InMemoryTokenRepository,
        leave_repo: InMemoryLeaveDateRepository,
        calendar: StubCalendarAdapter,
    ) -> None:
        token_repo.save(token)
        leave.calendar_event_id = "existing-evt"
        calendar.events["existing-evt"] = leave

        use_case = SyncLeaveUseCase(calendar, token_repo, leave_repo)
        result = use_case.execute(leave)

        assert result.sync_status == SyncStatus.SYNCED
        assert calendar.events["existing-evt"] is leave


# ---------------------------------------------------------------------------
# AuthorizeCalendarUseCase tests
# ---------------------------------------------------------------------------

class TestAuthorizeCalendarUseCase:
    def test_saves_token(
        self,
        token: CalendarToken,
        token_repo: InMemoryTokenRepository,
    ) -> None:
        use_case = AuthorizeCalendarUseCase(token_repo)
        use_case.execute(token)

        stored = token_repo.find_by_employee("emp-1")
        assert stored is token


# ---------------------------------------------------------------------------
# RevokeCalendarUseCase tests
# ---------------------------------------------------------------------------

class TestRevokeCalendarUseCase:
    def test_removes_token(
        self,
        token: CalendarToken,
        token_repo: InMemoryTokenRepository,
    ) -> None:
        token_repo.save(token)
        use_case = RevokeCalendarUseCase(token_repo)
        use_case.execute("emp-1")

        assert token_repo.find_by_employee("emp-1") is None
