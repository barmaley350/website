"""FastAPI dependencies for database access.

Provides the shared ``DBDependency`` instance and dependency callables that
inject an asynchronous session or engine into request handlers.

"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.core_dependencies.db_dependency import DBDependency

db = DBDependency()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an asynchronous database session.

    Opens a session from the session factory for the duration of the
    request and closes it automatically when the generator finishes.

    Yields:
        An asynchronous SQLAlchemy session bound to the configured engine.

    """
    async with db.db_session() as session:
        yield session


def get_engine() -> AsyncEngine:
    """Return the shared asynchronous database engine.

    Returns:
        The SQLAlchemy asynchronous engine instance.

    """
    return db.db_engine


async def dispose_engine() -> None:
    """Dispose the shared engine if it was created.

    Called on application shutdown; safe when no query was executed because the
    engine is never created just to be disposed.
    """
    if db.engine_created:
        await db.db_engine.dispose()
