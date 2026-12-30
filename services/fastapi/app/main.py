"""Application entry point for the FastAPI service.

Creates the ``FastAPI`` instance, registers exception handlers and
includes all API routers. Exposed as ``app.main:app``.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.apps.models  # регистрирует все ORM-модели
from app.apps import routers
from app.core.dependencies import dispose_all
from app.core.exceptions import register_exception_handlers


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Manage application lifespan resources.

    Releases shared resources after the application stops serving requests.

    Args:
        _app: The FastAPI application whose lifespan is managed.

    Yields:
        Control back to the application for the duration of its lifetime.
    """
    try:
        yield
    finally:
        await dispose_all()


app = FastAPI(title="TestAPI", version="1.0.0", root_path="/backend", lifespan=lifespan)

register_exception_handlers(app)


app.include_router(routers.project)
app.include_router(routers.main)
app.include_router(routers.stat)
