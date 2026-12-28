"""Database engine and session factory configuration.

Builds the SQLAlchemy async engine and session factory from application
settings and keeps them in a single ``DBDependency`` instance.

"""

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.settings import get_settings

settings = get_settings()


class DBDependency:
    """Asynchronous database dependency container.

    Manages the lifecycle of the SQLAlchemy asynchronous engine and the
    session factory used to create database sessions.

    Attributes:
        _engine: Asynchronous SQLAlchemy engine instance.
        _session_factory: Factory used to create asynchronous sessions.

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

    @property
    def db_session(self) -> async_sessionmaker[AsyncSession]:
        """Return the session factory.

        Returns:
            The asynchronous session factory bound to the engine.

        """
        return self._session_factory

    @property
    def db_engine(self) -> AsyncEngine:
        """Return the database engine.

        Returns:
            The asynchronous SQLAlchemy database engine.

        """
        return self._engine
