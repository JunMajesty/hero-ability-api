"""Generic CRUD base.

Kept close to upstream src/app/crud/base.py. Two deliberate fixes:

1. count(): upstream ran `(await db.scalar(self._get(query_filter))).count()`,
   which materializes every row from `SELECT *` and counts in Python. This fork
   uses `SELECT count(*)` in SQL. Both implementations are exposed so the
   benchmark can compare them honestly (see scripts/benchmark.py).

2. get_all_deleted(): upstream referenced `self.model.is_deleted`; kept as-is.
"""

from collections.abc import Sequence
from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: type[ModelType]):
        self.model = model

    def _get(self, query_filter=None):
        sel = select(self.model)
        if query_filter is not None:
            sel = query_filter.filter(sel)
            sel = query_filter.sort(sel)
        if hasattr(self.model, "deleted_at"):
            sel = sel.where(self.model.deleted_at.is_(None))
        return sel

    async def count_legacy(self, db: AsyncSession, query_filter=None) -> int:
        """Upstream strategy: fetch all matching rows, count them in Python."""
        rows = (await db.scalars(self._get(query_filter))).all()
        return len(rows)

    async def count(self, db: AsyncSession, query_filter=None) -> int:
        """Optimized strategy: let the database count with SELECT count(*)."""
        stmt = select(func.count()).select_from(self._get(query_filter).subquery())
        return int(await db.scalar(stmt) or 0)

    async def get(self, db: AsyncSession, id: Any) -> ModelType | None:
        return await db.scalar(self._get().where(self.model.id == id))

    async def exists(self, db: AsyncSession, id: Any) -> bool:
        return await self.get(db, id) is not None

    async def get_all(self, db: AsyncSession, query_filter=None) -> Sequence[ModelType]:
        return (await db.scalars(self._get(query_filter))).all()

    async def get_multi(
        self, db: AsyncSession, query_filter=None, skip: int = 0, limit: int = 100
    ) -> Sequence[ModelType]:
        return (await db.scalars(self._get(query_filter).offset(skip).limit(limit))).all()

    async def create(self, db: AsyncSession, obj_in: CreateSchemaType) -> ModelType:
        data = obj_in.model_dump(exclude_unset=True)
        db_obj = self.model(**data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(self, db: AsyncSession, id: Any, obj_in: UpdateSchemaType | dict[str, Any]) -> ModelType | None:
        db_obj = await self.get(db, id)
        if not db_obj:
            return None
        data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)
        for field, value in data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, id: Any) -> ModelType | None:
        db_obj = await self.get(db, id)
        if not db_obj:
            return None
        from datetime import datetime, timezone

        db_obj.deleted_at = datetime.now(timezone.utc)
        db_obj.is_deleted = True
        db.add(db_obj)
        await db.commit()
        return db_obj
