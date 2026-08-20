"""Google Calendar adapter — implements CalendarPort using the Google Calendar API."""

import logging
from datetime import datetime
from typing import Any, Dict

from googleapiclient.discovery import build  # type: ignore[import]
from google.oauth2.credentials import Credentials  # type: ignore[import]

from app.domain.models import CalendarToken, LeaveDate
from app.domain.ports import CalendarPort

logger = logging.getLogger(__name__)


def _build_service(token: CalendarToken) -> Any:
    """Construct an authenticated Google Calendar API service client."""
    creds = Credentials(
        token=token.access_token,
        refresh_token=token.refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        expiry=token.token_expiry,
    )
    return build("calendar", "v3", credentials=creds, cache_discovery=False)


def _event_body(leave: LeaveDate) -> Dict[str, Any]:
    return {
        "summary": leave.title,
        "description": leave.description or "",
        "start": {"date": leave.start_date.isoformat()},
        "end": {"date": leave.end_date.isoformat()},
    }


class GoogleCalendarAdapter(CalendarPort):
    """Adapter that talks to the Google Calendar REST API."""

    def create_event(self, token: CalendarToken, leave: LeaveDate) -> str:
        service = _build_service(token)
        event = (
            service.events()
            .insert(calendarId=token.calendar_id, body=_event_body(leave))
            .execute()
        )
        logger.info("Created Google Calendar event %s for employee %s.", event["id"], leave.employee_id)
        return event["id"]

    def update_event(self, token: CalendarToken, leave: LeaveDate) -> None:
        if not leave.calendar_event_id:
            raise ValueError("Cannot update an event without a calendar_event_id.")
        service = _build_service(token)
        service.events().update(
            calendarId=token.calendar_id,
            eventId=leave.calendar_event_id,
            body=_event_body(leave),
        ).execute()
        logger.info("Updated Google Calendar event %s.", leave.calendar_event_id)

    def delete_event(self, token: CalendarToken, event_id: str) -> None:
        service = _build_service(token)
        service.events().delete(calendarId=token.calendar_id, eventId=event_id).execute()
        logger.info("Deleted Google Calendar event %s.", event_id)
