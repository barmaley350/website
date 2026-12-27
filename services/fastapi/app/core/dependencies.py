from collections.abc import AsyncGenerator

from sqlalchemy import Engine
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.core_dependencies.db_dependency import DBDependency

db = DBDependency()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with db.db_session() as session:
        yield session


def get_engine():
    return db.db_engine


def get_sync_engine() -> Engine:
    return db.sync_db_engine
