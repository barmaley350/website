"""PostgreSQL connection settings.

Variables are prefixed with ``POSTGRES_`` because they describe the database
resource: the same values are read by the API, Alembic and Docker Compose,
which passes them to the ``postgres`` container.

"""

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

from app.core.core_settings.env_files import ENV_FILES


class PostgresSettings(BaseSettings):
    """PostgreSQL connection settings.

    Loads connection parameters from the ``.env`` files or from environment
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
        env_file=ENV_FILES,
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
