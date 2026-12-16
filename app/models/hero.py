"""Hero model.

Difference from upstream src/app/models/hero.py:
- upstream declared `ability_id: Mapped[int]` while Ability.id is UUID and the
  create schema declares `ability_id: uuid.UUID | None`. This fork corrects the
  type to uuid.UUID so the foreign key is consistent with the referenced column.
- `index=True` on ability_id is the optimized state. scripts/benchmark.py builds
  its own unindexed table as the before-case, so the comparison stays honest.
"""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .mixins import SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from .ability import Ability


class Hero(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "heroes"

    name: Mapped[str] = mapped_column(nullable=False)
    ability_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("abilities.id"), nullable=True, index=True)
    ability: Mapped["Ability"] = relationship(back_populates="heroes")
