"""Database engine and session factory configuration.

The engine and the session factory are created on first access, so importing
the application does not require database settings.

"""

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
