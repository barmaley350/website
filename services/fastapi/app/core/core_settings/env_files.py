"""Paths to the ``.env`` files read by the settings models.

The service file is read first and the project root file second, so variables
declared at the project level are visible to every service and can be
overridden locally.

"""

from pathlib import Path

ENV_BACKEND = Path(__file__).resolve().parents[3] / ".env"
ENV_PROJECT = Path(__file__).resolve().parents[5] / ".env"

ENV_FILES = (ENV_BACKEND, ENV_PROJECT)
