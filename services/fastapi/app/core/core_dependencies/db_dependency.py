from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.settings import get_settings

settings = get_settings()


class DBDependency:
    """Manage the asynchronous database engine and session factory.

    Provides dependencies for creating SQLAlchemy asynchronous sessions and
    accessing the underlying asynchronous database engine.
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
        """Return the factory used to create asynchronous database sessions."""
        return self._session_factory

    @property
    def db_engine(self) -> AsyncEngine:
        """Return the asynchronous SQLAlchemy database engine."""
        return self._engine
