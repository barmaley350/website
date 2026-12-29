"""Database dependency providers for request handlers.

Exposes the ``DBSession`` annotation alias and the callables FastAPI uses to
inject a session or the engine. The runtime state itself lives in
:mod:`app.core.containers.db`, which does not depend on FastAPI.

"""

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.containers.db import db


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an asynchronous database session.

    Opens a session from the session factory for the duration of the
    request and closes it automatically when the generator finishes.

    Yields:
        An asynchronous SQLAlchemy session bound to the configured engine.

    """
    async with db.session_scope() as session:
        yield session


def get_engine() -> AsyncEngine:
    """Return the shared asynchronous database engine.

    Returns:
        The SQLAlchemy asynchronous engine instance.

    """
    return db.db_engine


DBSession = Annotated[AsyncSession, Depends(get_session)]
