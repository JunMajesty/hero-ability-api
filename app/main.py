"""FastAPI application.

Upstream main.py.jinja mounted SQLAlchemyMiddleware, StructLogMiddleware,
XForwardedMiddleware and CorrelationIdMiddleware. This fork keeps a single
session-per-request dependency (app/db.py) and drops the external-service
middleware that depended on PostgreSQL/Redis. The API surface is unchanged.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import router
from app.db import engine
from app.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Hero Ability API (fork)",
    version="0.2.0",
    description="Local fork of waza-ari/fastapi-template for engineering-depth demonstration.",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok"}
