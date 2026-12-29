"""Shutdown hooks for the shared resources.

``dispose_all`` is the single hook the application lifespan calls, so adding a
resource means adding its dispose function to that list only.

"""

from app.core.containers.db import db


async def dispose_database() -> None:
    """Dispose the shared database engine if it was created.

    Called on application shutdown; safe when no query was executed because the
    engine is never created just to be disposed.

    """
    if db.engine_created:
        await db.db_engine.dispose()


async def dispose_all() -> None:
    """Release every shared resource created during the application lifetime."""
    await dispose_database()
