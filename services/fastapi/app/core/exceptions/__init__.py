"""Exception handlers grouped by the error source.

``register_exception_handlers`` is the single entry point the application
calls; adding a group means adding its ``register_*`` call there.

"""

from fastapi import FastAPI

from app.core.exceptions.sqlalchemy import register_sqlalchemy_handlers

__all__ = ["register_exception_handlers"]


def register_exception_handlers(app: FastAPI) -> None:
    """Register every exception handler group on the application.

    Args:
        app: FastAPI application to attach the handlers to.

    """
    register_sqlalchemy_handlers(app)
