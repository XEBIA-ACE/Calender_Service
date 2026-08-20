# AGENTS.md — Calendar Integration Service

## 1. Stack

| Technology / Library | Role |
|---|---|
| **Python 3.12** | Primary runtime |
| **FastAPI** | REST API framework for webhook endpoints and health checks |
| **google-api-python-client** | Google Calendar API client |
| **google-auth / google-auth-oauthlib** | OAuth 2.0 authorisation and token management |
| **google-auth-httplib2** | HTTP transport for Google auth |
| **SQLAlchemy 2.x** | ORM for persisting OAuth tokens and sync state |
| **Alembic** | Database schema migrations |
| **PostgreSQL** | Persistent store for tokens, sync logs, and calendar mappings |
| **Redis** | Token cache and idempotency key store |
| **Celery** | Async task queue for background sync jobs |
| **Pydantic v2** | Request/response validation and settings management |
| **httpx** | Async HTTP client for internal service calls |
| **pytest / pytest-asyncio** | Test runner and async test support |
| **pytest-cov** | Coverage reporting |
| **factory-boy** | Test fixture factories |
| **respx** | Mock httpx calls in tests |
| **Alembic** | DB migration management |
| **Docker / docker-compose** | Containerisation and local orchestration |
| **GitHub Actions** | CI pipeline |

---

## 2. Project Structure

```
calendar-integration-service/
├── AGENTS.md                        # This file
├── tasks.md                         # Agent-generated task checklist (created before coding)
├── README.md                        # Human-readable service overview
├── pyproject.toml                   # PEP 517 build config, dependencies, tool settings
├── poetry.lock                      # Locked dependency tree
├── .env.example                     # Environment variable template (no secrets)
├── .gitignore
├── Dockerfile                       # Production image
├── docker-compose.yml               # Local dev: app + postgres + redis + celery worker
├── docker-compose.test.yml          # Isolated test environment
├── alembic.ini                      # Alembic configuration
│
├── alembic/
│   ├── env.py                       # Alembic runtime environment
│   └── versions/                    # Auto-generated migration scripts
│
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI app factory and lifespan handler
│   ├── config.py                    # Pydantic BaseSettings — all env vars
│   ├── dependencies.py              # FastAPI dependency injection (DB session, auth, etc.)
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── router.py                # Top-level APIRouter aggregator
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py              # OAuth callback, token revocation endpoints
│   │   │   ├── calendars.py         # Calendar listing and mapping endpoints
│   │   │   ├── sync.py              # Trigger/status endpoints for leave sync
│   │   │   └── health.py            # /health and /ready probes
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── exceptions.py            # Custom exception hierarchy
│   │   ├── logging.py               # Structured JSON logging setup
│   │   └── security.py             # Token encryption/decryption helpers
│   │
│   ├── db/
│   │   ├── __init__.py
│   │   ├── base.py                  # SQLAlchemy declarative base
│   │   ├── session.py               # Async engine and session factory
│   │   └── models/
│   │       ├── __init__.py
│   │       ├── oauth_token.py       # OAuthToken model (encrypted refresh token, expiry)
│   │       ├── calendar_mapping.py  # Maps employee IDs to Google Calendar IDs
│   │       └── sync_log.py          # Audit log of sync operations
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py                  # OAuth flow request/response schemas
│   │   ├── calendar.py              # Calendar and event schemas
│   │   └── sync.py                  # Sync job request/response schemas
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── google_calendar.py       # Wrapper around google-api-python-client
│   │   ├── token_manager.py         # CRUD for OAuth tokens; refresh logic
│   │   ├── sync_service.py          # Orchestrates leave-date → calendar-event sync
│   │   └── calendar_mapper.py       # Resolves employee → calendar mapping
│   │
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── celery_app.py            # Celery application instance and config
│   │   └── sync_tasks.py            # Celery tasks wrapping sync_service calls
│   │
│   └── utils/
│       ├── __init__.py
│       ├── datetime_utils.py        # Timezone-aware date helpers
│       └── retry.py                 # Exponential back-off decorator
│
└── tests/
    ├── conftest.py                  # Shared fixtures: test DB, fake Google client, etc.
    ├── factories/
    │   ├── __init__.py
    │   ├── oauth_token_factory.py
    │   ├── calendar_mapping_factory.py
    │   └── sync_log_factory.py
    ├── unit/
    │   ├── __init__.py
    │   ├── services/
    │   │   ├── test_google_calendar.py
    │   │   ├── test_token_manager.py
    │   │   ├── test_sync_service.py
    │   │   └── test_calendar_mapper.py
    │   ├── tasks/
    │   │   └── test_sync_tasks.py
    │   └── utils/
    │       ├── test_datetime_utils.py
    │       └── test_retry.py
    ├── integration/
    │   ├── __init__.py
    │   ├── test_auth_endpoints.py
    │   ├── test_calendar_endpoints.py
    │   └── test_sync_endpoints.py
    └── e2e/
        ├── __init__.py
        └── test_full_sync_flow.py   # Runs against docker-compose.test.yml
```

---

## 3. Required Workflow

The agent **must** follow these steps in order. Do not skip or reorder them.

### Step 1 — Read All Specifications
- Read every story/spec file provided in the repository before writing any code.
- Identify all acceptance criteria, edge cases, and data contracts.
- Note all external dependencies (Google Calendar API scopes, token storage requirements).

### Step 2 — Create `tasks.md`
- Create `tasks.md` at the repository root before writing any implementation code.
- Break the work into discrete, checkable tasks using the format below.
- Do not proceed to Step 3 until `tasks.md` is committed.

```markdown
# tasks.md

## In Progress
- [ ] <task description> — <file(s) affected>

## Completed
- [x] <task description>
```

### Step 3 — Implement in Dependency Order
Follow this strict implementation sequence:

1. `pyproject.toml` — declare all dependencies
2. `app/config.py` — all settings via `pydantic-settings`; fail fast on missing env vars
3. `app/db/` — models, session, base; run `alembic revision --autogenerate`
4. `app/core/` — exceptions, logging, security helpers
5. `app/services/` — business logic; no FastAPI imports allowed here
6. `app/tasks/` — Celery app and tasks wrapping services
7. `app/api/` — route handlers calling services only; no direct DB access in routes
8. `app/main.py` — wire everything together in the app factory
9. `Dockerfile` + `docker-compose.yml`
10. CI pipeline (`.github/workflows/`)

### Step 4 — Write Tests Alongside Each Module
- Write tests immediately after implementing each module (not at the end).
- Update `tasks.md` checkboxes as each task completes.
- Every service method must have a corresponding unit test before moving to the next module.

### Step 5 — Validate
Run the full validation suite before marking work complete:

```bash
# 1. Lint and type-check
ruff check app/ tests/
mypy app/

# 2. Unit + integration tests with coverage
pytest tests/unit/ tests/integration/ \
  --cov=app \
  --cov-report=term-missing \
  --cov-fail-under=90

# 3. Build Docker image
docker build -t calendar-integration-service:dev .

# 4. Smoke test via docker-compose
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

All five checks must pass. Fix failures before declaring the task done.

---

## 4. Coding Conventions

### General Python
- Target **Python 3.12**; use `from __future__ import annotations` in every file.
- Enforce **PEP 8** via `ruff` (line length: 100).
- Use **type hints on every function signature** — no `Any` without an explanatory comment.
- Prefer `async def` for all I/O-bound functions; use `asyncio.gather` for concurrency.
- Never use bare `except:`; always catch specific exception types.

### Naming
| Construct | Convention | Example |
|---|---|---|
| Modules / packages | `snake_case` | `token_manager.py` |
| Classes | `PascalCase` | `OAuthToken`, `SyncService` |
| Functions / methods | `snake_case` | `refresh_access_token()` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_ATTEMPTS` |
| Pydantic schemas | `PascalCase` + suffix | `SyncRequestSchema` |
| SQLAlchemy models | `PascalCase` | `OAuthToken` |
| Celery tasks | `snake_case` decorated | `@app.task` named `sync.perform_leave_sync` |

### Architecture Patterns
- **Layered architecture**: `api → services → db`. Routes must not import from `db.models` directly.
- **Dependency injection**: Use FastAPI `Depends()` for DB sessions, token managers, and Google clients.
- **Repository pattern**: All DB queries live in `services/` or dedicated `repositories/` — never inline in route handlers.
- **Service layer is framework-agnostic**: No FastAPI, Celery, or HTTP-specific imports in `app/services/`.
- **Settings are a singleton**: Import `from app.config import settings` everywhere; never read `os.environ` directly outside `config.py`.
- **Secrets never logged**: The logging setup must redact `access_token`, `refresh_token`, and `client_secret` fields.

### Google Calendar API Specifics
- All Google API calls must go through `app/services/google_calendar.py` — no direct `googleapiclient` calls elsewhere.
- Store **encrypted** refresh tokens in the database; use `app/core/security.py` for Fernet-based encryption.
- Implement token refresh proactively: refresh if `expires_at - now < 5 minutes`.
- Use **service-account credentials** for server-to-server sync; use **OAuth 2.0 user credentials** for per-user calendar access. Handle both flows.
- Respect Google API rate limits: wrap all Calendar API calls with the exponential back-off in `app/utils/retry.py`.

### Error Handling
- Define a custom exception hierarchy in `app/core/exceptions.py`:
  - `CalendarIntegrationError` (base)
  - `TokenExpiredError`, `TokenRefreshError`
  - `CalendarNotFoundError`
  - `SyncConflictError`
  - `GoogleApiError`
- Map exceptions to HTTP status codes in a FastAPI exception handler registered in `main.py`.

---

## 5. Testing

### Philosophy
- **Unit tests** mock all external I/O (Google API, DB, Redis).
- **Integration tests** use a real test PostgreSQL database (via `docker-compose.test.yml`) and mock only the Google API.
- **E2E tests** run the full stack; skip in CI unless the `E2E` environment variable is set to `true`.

### Coverage Requirement
- **Minimum 90% line coverage** across `app/`. The CI pipeline enforces `--cov-fail-under=90`.
- 100% coverage required for `app/services/token_manager.py` and `app/core/security.py`.

### Test File Conventions
- Mirror the `app/` structure under `tests/unit/` and `tests/integration/`.
- Test function names: `test_<function_name>_<scenario>` e.g. `test_refresh_access_token_expired_token`.
- Use `pytest.mark.asyncio` for all async tests.
- Use `pytest.mark.parametrize` for boundary/edge-case variations.

### Fixtures (`tests/conftest.py`)
```python
# Required fixtures to implement:
# - async_client: AsyncClient wrapping the FastAPI app
# - db_session: Async SQLAlchemy session against test DB
# - mock_google_calendar_service: respx mock for Google Calendar API
# - valid_oauth_token: OAuthToken factory instance
# - expired_oauth_token: OAuthToken with past expiry
# - sample_leave_event: dict matching Google Calendar event schema
```

### Running Tests
```bash
# Unit tests only (no Docker required)
pytest tests/unit/ -v --cov=app --cov-report=term-missing

# Integration tests (requires docker-compose.test.yml running)
pytest tests/integration/ -v --cov=app --cov-report=term-missing

# Full suite with coverage gate
pytest tests/unit/ tests/integration/ \
  --cov=app \
  --cov-report=html:htmlcov \
  --cov-fail-under=90

# E2E (explicit opt-in)
E2E=true pytest tests/e2e/ -v
```

---

## 6. Docker & CI

### Dockerfile
```dockerfile
# syntax=docker/dockerfile:1

# ── Build stage ──────────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /build
RUN pip install poetry==1.8.*
COPY pyproject.toml poetry.lock ./
RUN poetry export -f requirements.txt --without-hashes -o requirements.txt

# ── Runtime stage ─────────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production

WORKDIR /app
RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser

COPY --from=builder /build/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini .

USER appuser
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
```

### docker-compose.yml (local dev)
```yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    env_file: .env
    depends_on:
      postgres: { condition: service_healthy }
      redis: { condition: service_healthy }

  worker:
    build: .
    command: celery -A app.tasks.celery_app worker --loglevel=info --concurrency=4
    env_file: .env
    depends_on: [api]

  