"""Tests for in-memory repository adapters."""

from datetime import date, datetime, timedelta

import pytest

from app.adapters.in_memory_repositories import (
    InMemoryLeaveDateRepository,
    InMemoryTokenRepository,
)
from app.domain.models import CalendarToken, LeaveDate


@pytest.fixture()
def token() -> CalendarToken:
    return CalendarToken(
        employee_id="emp-42",
        access_token="tok",
        refresh_token="ref",
        token_expiry=datetime.utcnow() + timedelta(hours=1),
    )


@pytest.fixture()
def leave() -> LeaveDate:
    return LeaveDate(
        employee_id="emp-42",
        start_date=date(2024, 8, 1),
        end_date=date(2024, 8, 3),
        title="Sick Leave",
    )


class TestInMemoryTokenRepository:
    def test_save_and_find(self, token: CalendarToken) -> None:
        repo = InMemoryTokenRepository()
        repo.save(token)
        assert repo.find_by_employee("emp-42") is token

    def test_find_missing_returns_none(self) -> None:
        repo = InMemoryTokenRepository()
        assert repo.find_by_employee("nobody") is None

    def test_delete_removes_token(self, token: CalendarToken) -> None:
        repo = InMemoryTokenRepository()
        repo.save(token)
        repo.delete("emp-42")
        assert repo.find_by_employee("emp-42") is None

    def test_delete_nonexistent_is_noop(self) -> None:
        repo = InMemoryTokenRepository()
        repo.delete("nobody")  # should not raise


class TestInMemoryLeaveDateRepository:
    def test_save_and_find_by_employee(self, leave: LeaveDate) -> None:
        repo = InMemoryLeaveDateRepository()
        repo.save(leave)
        results = repo.find_by_employee("emp-42")
        assert leave in results

    def test_find_by_employee_empty(self) -> None:
        repo = InMemoryLeaveDateRepository()
        assert repo.find_by_employee("nobody") == []
