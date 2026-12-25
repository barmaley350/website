from functools import lru_cache

from sqlalchemy.orm import declarative_base

from app.core.core_settings.base_settings import MyBaseSettings


class Settings():
    base_settings: MyBaseSettings = MyBaseSettings()  # pyright: ignore[reportCallIssue]


@lru_cache
def get_settings() -> Settings:
    return Settings()


Base = declarative_base()
