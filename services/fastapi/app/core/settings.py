from functools import lru_cache
from pathlib import Path

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL
from sqlalchemy.orm import declarative_base

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class MyBaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_prefix="POSTGRES_",
        env_file_encoding="utf8",
        extra="ignore",
    )

    db_name: str
    db_user: str
    db_password: str
    db_host: str
    db_port: int = 5432
    db_echo: bool = False

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


@lru_cache
def get_settings() -> MyBaseSettings:
    return MyBaseSettings()  # pyright: ignore[reportCallIssue]


Base = declarative_base()

# from sqlalchemy.orm import declarative_base
#
# from app.core.core_settings.base_settings import MyBaseSettings
# from app.core.core_settings.db_settings import DBSettings
#
#
# class Settings(MyBaseSettings):
#     db_settings: DBSettings = DBSettings() # type: ignore
#
#
# settings = Settings()
# Base = declarative_base()
