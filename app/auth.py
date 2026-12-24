"""Shared-token check for this service's endpoints.

The token is read on every request from SERVICES_TOKEN, else from the file
SERVICES_TOKEN_FILE (default ~/.config/homelab/services-token). With neither,
requests are let through, so callers can be updated before the token exists.
/health and /health/deep stay open for monitoring.
"""

import hmac
import os

from fastapi import Request
from fastapi.responses import JSONResponse

OPEN_PATHS = {"/health", "/health/deep"}


def services_token() -> str:
    value = os.environ.get("SERVICES_TOKEN", "").strip()
    if value:
        return value
    path = os.environ.get("SERVICES_TOKEN_FILE") or os.path.expanduser("~/.config/homelab/services-token")
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().strip()
    except FileNotFoundError:
        return ""


async def require_token(request: Request, call_next):
    token = services_token()
    if token and request.url.path not in OPEN_PATHS:
        given = request.headers.get("authorization", "")
        if not hmac.compare_digest(given.encode(), f"Bearer {token}".encode()):
            return JSONResponse({"detail": "Wrong or missing token"}, status_code=401)
    return await call_next(request)
