import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

import app.cache as cache_module
import app.rate_limit as rate_limit_module
from app.db import get_session
from app.main import app
from app.models import User
from app.security import create_access_token
from tests.fakes import FakeRedis

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://destiny@localhost:5432/mnemo_test",
)


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch: pytest.MonkeyPatch) -> FakeRedis:
    fake = FakeRedis()
    monkeypatch.setattr(cache_module, "redis_client", fake)
    monkeypatch.setattr(rate_limit_module, "redis_client", fake)
    return fake


@pytest_asyncio.fixture
async def engine() -> AsyncGenerator[AsyncEngine]:
    """Session-scoped async engine for test DB."""
    eng = create_async_engine(TEST_DATABASE_URL, echo=False)
    yield eng
    await eng.dispose()

@pytest_asyncio.fixture
async def db(engine: AsyncEngine) -> AsyncGenerator[AsyncSession]:
    """Per-test async session. Truncates tables after each test."""
    SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)
    async with SessionLocal() as session:
        yield session
    
    # 清空(每测试后做)
    async with engine.begin() as conn:
        await conn.execute(
            text("TRUNCATE users, cards, tags, card_tags RESTART IDENTITY CASCADE")
        )

@pytest_asyncio.fixture
async def client(db: AsyncSession) -> AsyncGenerator[AsyncClient]:
    async def override_get_session() -> AsyncGenerator[AsyncSession]:
        yield db

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def current_user(db: AsyncSession) -> User:
    user = User(id=1, email="test@example.com", password_hash="hash")
    db.add(user)
    await db.commit()
    return user
    

@pytest.fixture
def auth_headers(current_user: User) -> dict[str, str]:
    token = create_access_token(current_user.id)
    return {"Authorization": f"Bearer {token}"}
