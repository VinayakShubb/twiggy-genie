"""Database connection shared by the REST API and the MCP server."""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings


def create_database_engine(database_url: str) -> AsyncEngine:
    """Create the connection pool for one database."""
    return create_async_engine(
        database_url,
        # Neon closes idle connections, so check each one before using it.
        pool_pre_ping=True,
        # Neon's pooler shares connections between clients, which breaks prepared statements.
        connect_args={"prepare_threshold": None},
    )


engine = create_database_engine(get_settings().app_database_url)
open_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: one database session per request."""
    async with open_session() as session:
        yield session
