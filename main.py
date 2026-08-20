"""Entry point for the Calendar Integration Service."""

import uvicorn

from app.adapters.http_api import app  # noqa: F401 — re-exported for ASGI servers

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
