"""Database layer for the fork.

Upstream (waza-ari/fastapi-template) uses PostgreSQL via asyncpg and injects a
session with fastapi_async_sqlalchemy.SQLAlchemyMiddleware. This fork replaces
that with a plain SQLAlchemy async engine over SQLite so the project runs
locally with no external services. The change is documented in README.md.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

DATABASE_URL = "sqlite+aiosqlite:///./hero_ability.db"

engine = create_async_engine(DATABASE_URL, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields one async session per request."""
    async with AsyncSessionLocal() as session:
        yield session
