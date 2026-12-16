"""Declarative base.

Fields and relationships mirror upstream src/app/models/*.py. Server-side
defaults that are PostgreSQL-specific (gen_random_uuid(), current_timestamp(0))
are dropped because SQLite does not accept them; Python-side defaults from the
upstream mixins are kept.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
