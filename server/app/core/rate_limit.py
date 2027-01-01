"""Bounded, per-process rate limiter for the API's exposed routes."""

from collections.abc import Awaitable, Callable
from math import ceil
from time import monotonic

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from app.core.config import settings

WINDOW_SECONDS = 60
MAX_BUCKETS = 10_000


class RateLimiter:
    def __init__(self) -> None:
        self.counts: dict[tuple[str, str], int] = {}
        self.window_end = monotonic() + WINDOW_SECONDS

    def check(self, key: tuple[str, str], maximum: int) -> int | None:
        now = monotonic()
        if now >= self.window_end:
            self.counts.clear()
            self.window_end = now + WINDOW_SECONDS

        count = self.counts.get(key, 0)
        if count >= maximum or (count == 0 and len(self.counts) >= MAX_BUCKETS):
            return max(1, ceil(self.window_end - now))
        self.counts[key] = count + 1
        return None


def policy(request: Request) -> tuple[str, int] | None:
    if request.method == "OPTIONS":
        return None
    path = request.url.path
    if path == f"{settings.api_v1_prefix}/auth/login" and request.method == "POST":
        return "login", 10
    if path == f"{settings.api_v1_prefix}/auth/password" and request.method == "POST":
        return "change-password", 10
    if request.method == "GET" and (
        path.startswith(f"{settings.api_v1_prefix}/site/")
        or path == f"{settings.api_v1_prefix}/treatments"
    ):
        return "public", 100
    return None


async def rate_limit_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    selected = policy(request)
    if selected is None:
        return await call_next(request)

    category, maximum = selected
    # Do not trust user-supplied X-Forwarded-For without an explicitly trusted proxy.
    address = request.client.host if request.client else "unknown"
    retry_after = request.app.state.rate_limiter.check((category, address), maximum)
    if retry_after is not None:
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Please try again shortly."},
            headers={"Retry-After": str(retry_after)},
        )
    return await call_next(request)
