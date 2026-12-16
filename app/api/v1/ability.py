"""Ability endpoints. Paths and methods mirror the upstream generated routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import models, schemas
from app.crud import crud_ability
from app.db import get_db

router = APIRouter(prefix="/ability", tags=["abilities"])


@router.get("/all", response_model=list[schemas.AbilitySchema])
async def read_all(db: AsyncSession = Depends(get_db)):
    return await crud_ability.get_all(db)


@router.get("/deleted", response_model=list[schemas.AbilitySchema])
async def read_deleted(db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(select(models.Ability).where(models.Ability.is_deleted.is_(True)))
    return rows.all()


@router.get("/count")
async def count_abilities(legacy: bool = False, db: AsyncSession = Depends(get_db)):
    if legacy:
        return {"count": await crud_ability.count_legacy(db), "strategy": "fetch-all-then-count"}
    return {"count": await crud_ability.count(db), "strategy": "sql-count-star"}


@router.post("", response_model=schemas.AbilitySchema, status_code=201)
async def create_ability(payload: schemas.AbilityCreateSchema, db: AsyncSession = Depends(get_db)):
    return await crud_ability.create(db, payload)


@router.get("/{ability_id}", response_model=schemas.AbilitySchema)
async def read_ability(ability_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    ability = await crud_ability.get(db, ability_id)
    if not ability:
        raise HTTPException(status_code=404, detail="Ability not found")
    return ability


@router.patch("/{ability_id}", response_model=schemas.AbilitySchema)
async def update_ability(
    ability_id: uuid.UUID, payload: schemas.AbilityUpdateSchema, db: AsyncSession = Depends(get_db)
):
    ability = await crud_ability.update(db, ability_id, payload)
    if not ability:
        raise HTTPException(status_code=404, detail="Ability not found")
    return ability


@router.delete("/{ability_id}")
async def delete_ability(ability_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    ability = await crud_ability.delete(db, ability_id)
    if not ability:
        raise HTTPException(status_code=404, detail="Ability not found")
    return {"message": "Ability deleted successfully"}
