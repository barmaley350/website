from pathlib import Path

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"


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

    def _build_url(self, drivername: str) -> URL:
        return URL.create(
            drivername=drivername,
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_url(self) -> URL:
        return self._build_url("postgresql+asyncpg")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_sync_url(self) -> URL:
        return self._build_url("postgresql+psycopg2")
