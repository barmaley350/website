"""Seed the database with demo data through a Typer command.

This module exposes the ``seed`` CLI command, which fills the application
tables with generated demo records: categories, skills, geos, stages, users,
projects, comments and the relations between them. Data is produced by
``faker`` and the helpers from :mod:`app.scripts.modules.func`.

The command refuses to run when the schema already holds data; pass
``--drop`` to drop every table and re-apply the Alembic migrations first.

Usage::

    python -m app.scripts.seed_data --users 10 --projects 50 --drop
"""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

import typer
from alembic import command
from alembic.config import Config
from faker import Faker
from sqlalchemy import func as sa_func
from sqlalchemy import select, text

from app.apps.models import Category
from app.core.dependencies import db, get_session
from app.core.settings import Base

from .modules import func

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"
# get_session — асинхронный генератор для Depends; для `async with` нужен контекст.
session_scope = asynccontextmanager(get_session)

app = typer.Typer()
fake = Faker("ru_RU")


async def reset_schema() -> None:
    """Drop all project tables together with the Alembic version table.

    ``Base.metadata.drop_all`` does not know about ``alembic_version``, so the
    table is dropped explicitly. Resetting the stored revision lets a later
    ``alembic upgrade`` succeed even when the database references a revision
    that no longer exists in ``versions/``. The engine is disposed afterwards
    because its pooled connections belong to the current event loop.
    """
    engine = db.db_engine
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            # Base.metadata не содержит alembic_version, поэтому drop_all её не
            # удаляет. Без сброса версии `alembic upgrade`/`stamp` падают, если
            # в БД записана ревизия, которой больше нет в versions/.
            await conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
    finally:
        # Соединения пула привязаны к текущему event loop.
        await engine.dispose()


# Синхронная команда Typer – она просто запускает асинхронную логику
@app.command()
def seed(
    count_users: int = typer.Option(
        10, "--users", "-u", min=1, help="Количество пользователей"
    ),
    count_projects: int = typer.Option(
        50, "--projects", "-p", min=1, help="Количество проектов"
    ),
    count_comments: int = typer.Option(
        50,
        "--comments-per-project",
        "-c",
        min=1,
        help="Максимум комментариев на один проект",
    ),
    *,
    drop_first: bool = typer.Option(
        False,  # noqa: FBT003
        "--drop",
        help="Пересоздать схему по миграциям перед заполнением",
        show_default=True,
    ),
) -> None:
    """Fill the database with generated demo data.

    Args:
        count_users: Number of users to create.
        count_projects: Number of projects to create.
        count_comments: Maximum number of comments per project.
        drop_first: Drop every table and re-apply migrations before seeding.
            Requires interactive confirmation.

    """
    if drop_first:
        typer.confirm(
            "⚠️ ВНИМАНИЕ: Это удалит ВСЕ таблицы в текущей БД! Продолжить?",
            abort=True,
        )
        typer.echo("Очистка и пересоздание схемы по миграциям...")
        asyncio.run(reset_schema())
        command.upgrade(Config(str(ALEMBIC_INI)), "head")

    asyncio.run(async_seed(count_users, count_projects, count_comments))


# Вся асинхронная работа здесь
async def async_seed(
    count_users: int,
    count_projects: int,
    count_comments: int,
) -> None:
    """Generate demo records for every domain model.

    Records are inserted in dependency order, starting from reference data and
    finishing with comments, all within a single session.

    Args:
        count_users: Number of users to create.
        count_projects: Number of projects to create.
        count_comments: Maximum number of comments per project.

    Raises:
        typer.Exit: If the database already contains data.

    """
    engine = db.db_engine

    try:
        async with session_scope() as session:
            if await session.scalar(select(sa_func.count()).select_from(Category)):
                typer.echo("В таблицах уже есть данные: запустите с --drop.")
                raise typer.Exit(code=1)

            categories = await func.create_categories(session, fake)
            skills = await func.create_skills(session)
            geos = await func.create_geos(session)
            stages = await func.create_stages(session)
            users = await func.create_users(session, fake, count_users)
            await func.create_user_skills(session, users, skills)
            projects = await func.create_projects(
                session, fake, count_projects, categories, geos, users, stages
            )
            await func.create_project_skills(session, projects, skills)
            await func.create_project_teams(session, projects, users)
            await func.create_projects_comments(
                session, fake, projects, users, count_comments
            )
            typer.echo("\nГотово!")
    finally:
        # Соединения пула привязаны к текущему event loop.
        await engine.dispose()


if __name__ == "__main__":
    app()
