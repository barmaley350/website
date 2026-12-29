"""Database engine and session factory container.

Keeps the runtime state of the database resource: the lazily created engine,
the session factory and the session context manager. The module avoids FastAPI
imports, so CLI commands and background workers can reuse it without loading
the web stack.

"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.settings import get_settings


class DBDependency:
    """Asynchronous database dependency container.

    Attributes:
        _engine: Engine created on the first :attr:`db_engine` access.
        _session_factory: Session factory created on the first
            :attr:`db_session` access.

    """

    def __init__(self) -> None:
        """Initialize an empty container without reading settings."""
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    @property
    def db_session(self) -> async_sessionmaker[AsyncSession]:
        """Return the session factory, creating it on first access.

        Returns:
            The asynchronous session factory bound to the shared engine.

        """
        if self._session_factory is None:
            self._session_factory = async_sessionmaker(
                bind=self.db_engine, expire_on_commit=False
            )
        return self._session_factory

    @property
    def db_engine(self) -> AsyncEngine:
        """Return the shared engine, creating it on first access.

        Returns:
            The asynchronous SQLAlchemy engine.

        """
        if self._engine is None:
            settings = get_settings()
            self._engine = create_async_engine(
                url=settings.postgres.database_url,
                echo=settings.postgres.db_echo,
                pool_pre_ping=True,
            )
        return self._engine

    @property
    def engine_created(self) -> bool:
        """Return whether the engine has already been created.

        Returns:
            ``True`` if :attr:`db_engine` was accessed at least once.

        """
        return self._engine is not None

    @asynccontextmanager
    async def session_scope(self) -> AsyncGenerator[AsyncSession, None]:
        """Open a session for the duration of the ``async with`` block.

        Works both inside FastAPI dependencies and in scripts that cannot use
        ``Depends``.

        Yields:
            An asynchronous session bound to the shared session factory.

        """
        async with self.db_session() as session:
            yield session


db = DBDependency()
