"""Hero endpoints.

Paths and methods mirror the upstream dynamically generated routes plus the
custom relationship endpoint. The duplicate enqueue_job call present upstream
(hero.py:24-25) is reduced to a single call; queue handling itself is a no-op
in this fork because Redis/ARQ are removed.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app import models, schemas
from app.crud import crud_hero
from app.db import get_db

router = APIRouter(prefix="/hero", tags=["heroes"])


@router.get("/all", response_model=list[schemas.HeroSchema])
async def read_all(db: AsyncSession = Depends(get_db)):
    return await crud_hero.get_all(db)


@router.get("/deleted", response_model=list[schemas.HeroSchema])
async def read_deleted(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select

    rows = await db.scalars(select(models.Hero).where(models.Hero.is_deleted.is_(True)))
    return rows.all()


@router.get("/count")
async def count_heroes(legacy: bool = False, db: AsyncSession = Depends(get_db)):
    """Return hero count. `legacy=true` uses the upstream fetch-all strategy."""
    if legacy:
        return {"count": await crud_hero.count_legacy(db), "strategy": "fetch-all-then-count"}
    return {"count": await crud_hero.count(db), "strategy": "sql-count-star"}


@router.post("", response_model=schemas.HeroSchema, status_code=201)
async def create_hero(payload: schemas.HeroCreateSchema, db: AsyncSession = Depends(get_db)):
    return await crud_hero.create(db, payload)


@router.get("/{hero_id}", response_model=schemas.HeroSchema)
async def read_hero(hero_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    hero = await crud_hero.get(db, hero_id)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    return hero


@router.patch("/{hero_id}", response_model=schemas.HeroSchema)
async def update_hero(hero_id: uuid.UUID, payload: schemas.HeroUpdateSchema, db: AsyncSession = Depends(get_db)):
    hero = await crud_hero.update(db, hero_id, payload)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    return hero


@router.delete("/{hero_id}")
async def delete_hero(hero_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    hero = await crud_hero.delete(db, hero_id)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    return {"message": "Hero deleted successfully"}


@router.get("/{hero_id}/ability", response_model=schemas.AbilitySchema)
async def get_hero_ability(hero_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Custom relationship endpoint from upstream hero.py:15-26."""
    from sqlalchemy import select

    hero = await db.scalar(
        select(models.Hero).where(models.Hero.id == hero_id, models.Hero.deleted_at.is_(None))
    )
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    ability = await db.scalar(select(models.Ability).where(models.Ability.id == hero.ability_id))
    if not ability:
        raise HTTPException(status_code=404, detail="Ability not found")
    # Upstream enqueued "print_hero" twice; the fork keeps one no-op call.
    return ability
