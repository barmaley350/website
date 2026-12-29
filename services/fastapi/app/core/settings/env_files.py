"""Paths to the ``.env`` files read by the settings groups.

The service file is read first and the project root second, so variables
declared at the project level are visible to every service and can be
overridden locally. Only existing files are included, so the same code works
both in the repository and inside a container where the service is mounted
at a different depth.

"""

from pathlib import Path

ENV_FILES: tuple[Path, ...] = tuple(
    directory / ".env"
    for directory in Path(__file__).resolve().parents
    if (directory / ".env").is_file()
)
