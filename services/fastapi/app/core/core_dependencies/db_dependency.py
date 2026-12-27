from functools import cached_property

from sqlalchemy import Engine, create_engine
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session, sessionmaker

from app.core.settings import get_settings

settings = get_settings()


class DBDependency:
    """Manage the database engines and session factories.

    Provides dependencies for creating SQLAlchemy asynchronous and synchronous
    sessions and accessing the underlying database engines.
    """

    def __init__(self) -> None:
        """Initialize the asynchronous database engine and session factory."""
        self._engine = create_async_engine(
            url=settings.base_settings.database_url,
            echo=settings.base_settings.db_echo,
            pool_pre_ping=True,
        )
        self._session_factory = async_sessionmaker(
            bind=self._engine, expire_on_commit=False
        )

        self._sync_engine = create_engine(
            url=settings.base_settings.database_sync_url,
            echo=settings.base_settings.db_echo,
            pool_pre_ping=True,
        )

        self._sync_session_factory = sessionmaker(
            bind=self._sync_engine, expire_on_commit=False
        )

    @property
    def db_session(self) -> async_sessionmaker[AsyncSession]:
        """Return the factory used to create asynchronous database sessions."""
        return self._session_factory

    @property
    def db_engine(self) -> AsyncEngine:
        """Return the asynchronous SQLAlchemy database engine."""
        return self._engine

    @cached_property
    def sync_db_engine(self) -> Engine:
        """Return the synchronous database engine, created on first access."""
        return self._sync_engine

    @cached_property
    def sync_db_session(self) -> sessionmaker[Session]:
        """Return the factory used to create synchronous database sessions."""
        return self._sync_session_factory
