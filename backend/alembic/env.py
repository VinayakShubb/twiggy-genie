"""Runs database migrations over Neon's direct (unpooled) connection."""

from alembic import context
from sqlalchemy import create_engine

from app.config import get_settings
from app.models import Base


def run_migrations() -> None:
    """Connect, then apply every migration that has not run yet."""
    engine = create_engine(get_settings().migration_database_url)
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=Base.metadata,
            # Genie's chat tables belong to LangGraph, which creates and updates them itself.
            include_name=lambda name, kind, _: kind != "table" or name in Base.metadata.tables,
        )
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
