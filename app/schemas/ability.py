"""Ability schemas. Field names mirror upstream src/app/schemas/ability.py."""

from pydantic import BaseModel, ConfigDict

from .mixins import SoftDeleteSchema, TimestampSchema, UUIDSchema, partial_model


class AbilityCreateSchema(BaseModel):
    name: str
    strength: int


class AbilitySchema(AbilityCreateSchema, UUIDSchema, TimestampSchema, SoftDeleteSchema):
    model_config = ConfigDict(from_attributes=True)


@partial_model
class AbilityUpdateSchema(AbilityCreateSchema):
    pass
