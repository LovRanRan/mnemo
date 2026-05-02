import os
from collections.abc import AsyncGenerator

import pytest_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://destiny@localhost:5432/mnemo_test",
)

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