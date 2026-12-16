"""Hero schemas. Field names mirror upstream src/app/schemas/hero.py."""

import uuid

from pydantic import BaseModel, ConfigDict

from .mixins import SoftDeleteSchema, TimestampSchema, UUIDSchema, partial_model


class HeroCreateSchema(BaseModel):
    name: str
    ability_id: uuid.UUID | None = None


class HeroSchema(HeroCreateSchema, UUIDSchema, TimestampSchema, SoftDeleteSchema):
    model_config = ConfigDict(from_attributes=True)


@partial_model
class HeroUpdateSchema(HeroCreateSchema):
    pass
