from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.core_dependencies.db_dependency import DBDependency

db = DBDependency()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with db.db_session() as session:
        yield session


def get_engine() -> AsyncEngine:
    return db.db_engine
