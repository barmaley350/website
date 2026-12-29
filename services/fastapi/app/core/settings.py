"""Application settings access and the shared SQLAlchemy declarative base.

Settings are read on the first access instead of at import time, so importing
the application does not require ``POSTGRES_*`` variables to be present.

"""

from functools import lru_cache

from sqlalchemy.orm import declarative_base

from app.core.core_settings.backend_settings import BackendSettings
from app.core.core_settings.db_settings import PostgresSettings


class AppSettings:
    """Aggregate of the settings groups used by the application.

    Each group is loaded from its own environment prefix, so adding a group
    only requires a new module and a new attribute here.

    Attributes:
        postgres: PostgreSQL connection settings.
        backend: Settings used only by the FastAPI service.

    """

    postgres: PostgresSettings
    backend: BackendSettings

    def __init__(self) -> None:
        """Load each settings group from the environment."""
        self.postgres = PostgresSettings()  # pyright: ignore[reportCallIssue]
        self.backend = BackendSettings()


@lru_cache
def get_settings() -> AppSettings:
    """Return the cached application settings.

    The settings are created on the first call and reused afterwards.

    Returns:
        The process-wide settings aggregate.

    """
    return AppSettings()


Base = declarative_base()
