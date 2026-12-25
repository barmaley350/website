from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.apps.projects.repositories import ProjectRepository
from app.apps.projects.services import ProjectService
from app.core.dependencies import get_session


async def get_project_repository(
    session: Annotated[AsyncSession, Depends(dependency=get_session)],
) -> ProjectRepository:
    return ProjectRepository(session)


# Зависимость, которая возвращает сервис
async def get_project_service(
    repo: Annotated[ProjectRepository, Depends(get_project_repository)],
) -> ProjectService:
    return ProjectService(repo)
