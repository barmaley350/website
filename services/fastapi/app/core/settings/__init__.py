"""Application settings access, aggregated from per-resource groups.

Settings are read on the first access instead of at import time, so importing
the application does not require ``POSTGRES_*`` variables to be present. Each
group reads its own environment prefix, so adding one requires a new module
and a new attribute on :class:`AppSettings`.

"""

from functools import lru_cache

from app.core.settings.backend import BackendSettings
from app.core.settings.db import PostgresSettings

__all__ = ["AppSettings", "BackendSettings", "PostgresSettings", "get_settings"]


class AppSettings:
    """Aggregate of the settings groups used by the application.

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
