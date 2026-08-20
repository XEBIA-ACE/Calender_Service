# Calendar Integration Service

A Python microservice that syncs employee leave dates with external calendars (Google Calendar) and manages OAuth 2.0 authorizations. Built following **hexagonal architecture** (ports & adapters).

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running with Docker](#running-with-docker)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Project Structure](#project-structure)

---

## Overview

| Responsibility | Details |
|---|---|
| Sync leave dates | Creates / updates / deletes Google Calendar events when leave is approved or cancelled |
| Manage authorizations | Stores and refreshes OAuth 2.0 tokens per employee |
| Health check | `GET /health` — used by load balancers and container orchestrators |

---

## Architecture

The service follows **hexagonal architecture** (also known as ports & adapters):

```
┌─────────────────────────────────────────────────────────┐
│                    Inbound Adapters                     │
│              (HTTP API — FastAPI routes)                │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                  Application Layer                      │
│          (SyncLeaveUseCase, AuthorizeCalendar…)         │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                    Domain Layer                         │
│         (LeaveDate, CalendarToken, Ports)               │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                  Outbound Adapters                      │
│   (GoogleCalendarAdapter, InMemoryRepositories, …)      │
└─────────────────────────────────────────────────────────┘
```

---

## Prerequisites

- Python 3.11+
- A Google Cloud project with the **Google Calendar API** enabled
- OAuth 2.0 credentials (Client ID + Secret)

---

## Getting Started

```bash
# 1. Clone the repository
git clone <repo-url>
cd calendar-integration-service

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt   # for tests

# 4. Configure environment
cp .env.example .env
# Edit .env with your Google OAuth credentials

# 5. Start the service
python main.py
# or
uvicorn main:app --reload
```

The service will be available at `http://localhost:8000`.

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GOOGLE_CLIENT_ID` | ✅ | — | Google OAuth2 client ID |
| `GOOGLE_CLIENT_SECRET` | ✅ | — | Google OAuth2 client secret |
| `GOOGLE_REDIRECT_URI` | ✅ | — | OAuth2 redirect URI |
| `APP_ENV` | ❌ | `development` | Runtime environment |
| `LOG_LEVEL` | ❌ | `INFO` | Logging verbosity |
| `PORT` | ❌ | `8000` | HTTP port |
| `DATABASE_URL` | ❌ | SQLite | Database connection string |

See `.env.example` for a full template.

---

## Running with Docker

```bash
# Build the image
docker build -t calendar-integration-service .

# Run the container
docker run --env-file .env -p 8000:8000 calendar-integration-service
```

---

## API Reference

### `GET /health`

Returns service liveness status.

**Response `200 OK`**
```json
{
  "status": "ok",
  "service": "calendar-integration-service"
}
```

Interactive docs are available at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`.

---

## Testing

```bash
pytest -v
```

The test suite covers:

- Health endpoint (status code, body, content-type)
- `SyncLeaveUseCase` — create, update, and missing-token scenarios
- `AuthorizeCalendarUseCase` and `RevokeCalendarUseCase`
- In-memory repository adapters

---

## Project Structure

```
calendar-integration-service/
├── app/
│   ├── domain/
│   │   ├── models.py          # LeaveDate, CalendarToken, SyncStatus
│   │   └── ports.py           # Abstract port interfaces
│   ├── application/
│   │   └── use_cases.py       # SyncLeave, Authorize, Revoke
│   └── adapters/
│       ├── google_calendar.py # Google Calendar API adapter
│       ├── http_api.py        # FastAPI inbound adapter
│       └── in_memory_repositories.py
├── tests/
│   ├── test_health.py
│   ├── test_use_cases.py
│   └── test_repositories.py
├── main.py                    # ASGI entry point
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── Dockerfile
├── .dockerignore
└── README.md
```
