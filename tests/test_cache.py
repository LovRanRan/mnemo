import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Tag, User
from tests.fakes import FakeRedis


async def test_list_tags_second_request_uses_cache(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
    fake_redis: FakeRedis,
) -> None:
    tag = Tag(user_id=current_user.id, name="ML")
    db.add(tag)
    await db.commit()

    first = await client.get("/tags", headers=auth_headers)
    assert first.status_code == 200
    assert first.json()[0]["name"] == "ML"

    await db.delete(tag)
    await db.commit()

    second = await client.get("/tags", headers=auth_headers)
    assert second.status_code == 200
    assert second.json()[0]["name"] == "ML"
    assert "tags:list:user:1:skip:0:limit:20" in fake_redis.values


async def test_login_rate_limit_returns_429(
    client: AsyncClient,
    fake_redis: FakeRedis,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "GLOBAL_RATE_LIMIT_REQUESTS", 100)
    monkeypatch.setattr(settings, "LOGIN_RATE_LIMIT_REQUESTS", 1)

    first = await client.post(
        "/auth/login",
        json={"email": "missing@example.com", "password": "wrong-password"},
    )
    assert first.status_code == 401

    second = await client.post(
        "/auth/login",
        json={"email": "missing@example.com", "password": "wrong-password"},
    )
    assert second.status_code == 429
    assert second.json()["detail"] == "Rate limit exceeded"
    assert second.headers["Retry-After"] == "60"
    assert fake_redis.counts["rate:login:ip:127.0.0.1"] == 2
