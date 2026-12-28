"""Application settings container and shared SQLAlchemy declarative base.

Exposes a cached ``Settings`` instance and the ``Base`` class inherited by
all ORM models.

"""

from functools import lru_cache

from sqlalchemy.orm import declarative_base

from app.core.core_settings.base_settings import MyBaseSettings


class Settings:
    """Aggregated application settings.

    Attributes:
        base_settings: Base settings loaded from the environment.

    """

    base_settings: MyBaseSettings = MyBaseSettings()  # pyright: ignore[reportCallIssue]


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings instance.

    The result is memoized, so repeated calls return the same object.

    Returns:
        The process-wide ``Settings`` instance.

    """
    return Settings()


Base = declarative_base()
