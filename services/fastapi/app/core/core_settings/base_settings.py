"""Base application settings sourced from the environment.

Reads PostgreSQL connection parameters from the ``.env`` file next to the
FastAPI service or from environment variables prefixed with ``POSTGRES_``.

"""

from pathlib import Path

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ENV_BACKEND = Path(__file__).resolve().parents[3] / ".env"
ENV_PROJECT = Path(__file__).resolve().parents[5] / ".env"


class MyBaseSettings(BaseSettings):
    """PostgreSQL connection settings.

    Loads connection parameters from ``ENV_FILE`` or from environment
    variables prefixed with ``POSTGRES_``; unknown keys are ignored.

    Attributes:
        db_name: Name of the target database.
        db_user: Database user name.
        db_password: Database user password.
        db_host: Database host.
        db_port: Database port, defaults to ``5432``.
        db_echo: Whether SQLAlchemy should echo executed SQL statements.

    """

    model_config = SettingsConfigDict(
        env_file=[ENV_BACKEND, ENV_PROJECT],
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
        """Build a SQLAlchemy URL from the configured connection parameters.

        Args:
            drivername: SQLAlchemy driver name, e.g. ``postgresql+asyncpg``.

        Returns:
            A SQLAlchemy URL composed of the settings fields.

        """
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
        """Return the asynchronous PostgreSQL URL used by the application.

        Returns:
            A SQLAlchemy URL with the ``postgresql+asyncpg`` driver.

        """
        return self._build_url("postgresql+asyncpg")
