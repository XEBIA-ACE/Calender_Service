"""Domain models for the Calendar Integration Service."""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class SyncStatus(str, Enum):
    PENDING = "pending"
    SYNCED = "synced"
    FAILED = "failed"


@dataclass
class LeaveDate:
    """Represents a leave date to be synced with an external calendar."""

    employee_id: str
    start_date: date
    end_date: date
    title: str
    description: Optional[str] = None
    calendar_event_id: Optional[str] = None
    sync_status: SyncStatus = SyncStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CalendarToken:
    """OAuth token for accessing an external calendar on behalf of a user."""

    employee_id: str
    access_token: str
    refresh_token: str
    token_expiry: datetime
    calendar_id: str = "primary"
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
