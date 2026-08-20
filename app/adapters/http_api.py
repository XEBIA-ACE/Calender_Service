"""FastAPI HTTP adapter — inbound port exposing REST endpoints."""

import logging
import os
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from app.adapters.in_memory_repositories import (
    InMemoryLeaveDateRepository,
    InMemoryTokenRepository,
)
from app.application.use_cases import (
    AuthorizeCalendarUseCase,
    RevokeCalendarUseCase,
    SyncLeaveUseCase,
)
from app.domain.models import CalendarToken, LeaveDate

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Calendar Integration Service",
    description="Syncs leave dates with external calendars and manages OAuth tokens.",
    version="0.1.0",
)

# ---------------------------------------------------------------------------
# Dependency wiring (simple in-memory defaults; swap for real adapters in prod)
# ---------------------------------------------------------------------------
_token_repo = InMemoryTokenRepository()
_leave_repo = InMemoryLeaveDateRepository()

# NOTE: GoogleCalendarAdapter is not wired here to avoid requiring credentials
# at startup. Replace the None below with a real CalendarPort implementation.
_calendar_adapter = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class HealthResponse(BaseModel):
    status: str
    service: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health", response_model=HealthResponse, tags=["ops"])
def health_check() -> Dict[str, Any]:
    """Return service liveness status."""
    return {"status": "ok", "service": "calendar-integration-service"}
