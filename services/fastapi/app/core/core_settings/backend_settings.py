"""Settings that belong only to the FastAPI service.

Variables are prefixed with ``BACKEND_`` so they cannot collide with the
project-wide variables read by other services. Every field must have a
default, because the group is built on the first settings access and must not
fail when the variable is absent.

"""

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.core_settings.env_files import ENV_FILES


class BackendSettings(BaseSettings):
    """Service-wide settings that are not tied to PostgreSQL.

    Loads values from the ``.env`` files or from environment variables
    prefixed with ``BACKEND_``; unknown keys are ignored.

    Attributes:
        debug: Whether the service runs with debug output enabled.

    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILES,
        env_prefix="BACKEND_",
        env_file_encoding="utf8",
        extra="ignore",
    )

    debug: bool = False
