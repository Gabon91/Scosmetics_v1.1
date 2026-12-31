import pytest
from fastapi.testclient import TestClient

from app.core import rate_limit
from app.main import app


def test_login_returns_429_after_ten_attempts() -> None:
    with TestClient(app) as client:
        for _ in range(10):
            response = client.post(
                "/api/v1/auth/login", json={"email": "missing@example.com", "password": "wrong-password"}
            )
            assert response.status_code == 401
        limited = client.post(
            "/api/v1/auth/login", json={"email": "missing@example.com", "password": "wrong-password"}
        )
    assert limited.status_code == 429
    assert 1 <= int(limited.headers["Retry-After"]) <= rate_limit.WINDOW_SECONDS


def test_public_reads_have_a_separate_bucket() -> None:
    with TestClient(app) as client:
        for _ in range(100):
            assert client.get("/api/v1/site/content").status_code == 200
        assert client.get("/api/v1/treatments").status_code == 429
        assert client.get("/health").status_code == 200
        assert client.post(
            "/api/v1/auth/login",
            json={"email": "missing@example.com", "password": "wrong-password"},
        ).status_code == 401


def test_rate_limit_resets_after_the_window(monkeypatch: pytest.MonkeyPatch) -> None:
    now = 100.0
    monkeypatch.setattr(rate_limit, "monotonic", lambda: now)
    limiter = rate_limit.RateLimiter()
    key = ("login", "local")

    assert limiter.check(key, 1) is None
    assert limiter.check(key, 1) == rate_limit.WINDOW_SECONDS
    now += rate_limit.WINDOW_SECONDS
    assert limiter.check(key, 1) is None
