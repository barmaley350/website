"""Application settings access and the shared SQLAlchemy declarative base.

Settings are read on the first access instead of at import time, so importing
the application does not require ``POSTGRES_*`` variables to be present.

"""

from functools import lru_cache

from sqlalchemy.orm import declarative_base

from app.core.core_settings.base_settings import MyBaseSettings


@lru_cache
def get_settings() -> MyBaseSettings:
    """Return the cached application settings.

    The settings are created on the first call and reused afterwards.

    Returns:
        The process-wide settings instance.

    """
    return MyBaseSettings()  # pyright: ignore[reportCallIssue]


Base = declarative_base()
