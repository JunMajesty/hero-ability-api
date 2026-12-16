"""Pydantic schema mixins. Mirrors upstream src/app/schemas/mixins.py."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, create_model, field_serializer


class UUIDSchema:
    id: uuid.UUID = Field(default_factory=uuid.uuid4)


class TimestampSchema:
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime | None = Field(default=None)

    @field_serializer("created_at")
    def serialize_dt(self, created_at: datetime | None, _info: Any) -> str | None:
        return created_at.isoformat() if created_at is not None else None

    @field_serializer("updated_at")
    def serialize_updated_at(self, updated_at: datetime | None, _info: Any) -> str | None:
        return updated_at.isoformat() if updated_at is not None else None


class SoftDeleteSchema:
    deleted_at: datetime | None = Field(default=None)
    is_deleted: bool = False

    @field_serializer("deleted_at")
    def serialize_dates(self, deleted_at: datetime | None, _info: Any) -> str | None:
        return deleted_at.isoformat() if deleted_at is not None else None


def partial_model(model: type[BaseModel]):
    """Create a variant of `model` where every field is optional (upstream helper)."""
    fields = {}
    for name, field in model.model_fields.items():
        annotation = field.annotation | None
        new = field
        new.annotation = annotation
        new.default = None
        fields[name] = (annotation, new)
    return create_model(f"Partial{model.__name__}", __base__=model, __module__=model.__module__, **fields)
