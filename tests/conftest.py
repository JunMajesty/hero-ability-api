"""Test fixtures using an isolated in-memory SQLite database.

The app's lifespan builds tables on its own on-disk engine; tests override the
get_db dependency so all endpoint work happens on a separate in-memory engine,
which is seeded explicitly here. No pytest-asyncio plugin is required.
"""

import asyncio
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db import get_db
from app.main import app
from app.models import Ability, Base, Hero


@pytest.fixture()
def db_env():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    Session = async_sessionmaker(engine, expire_on_commit=False)

    async def seed():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with Session() as s:
            ability = Ability(id=uuid.uuid4(), name="strength", strength=10)
            s.add(ability)
            await s.flush()
            for i in range(3):
                s.add(Hero(id=uuid.uuid4(), name=f"hero-{i}", ability_id=ability.id))
            await s.commit()
            return ability.id

    ability_id = asyncio.run(seed())
    return engine, Session, ability_id


@pytest.fixture()
def client(db_env):
    engine, Session, ability_id = db_env

    async def override_get_db():
        async with Session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
