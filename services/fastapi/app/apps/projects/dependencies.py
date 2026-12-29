from typing import Annotated

from fastapi import Depends

from app.apps.projects.repositories import ProjectRepository
from app.apps.projects.services import ProjectService
from app.core.dependencies import DBSession


async def get_project_repository(
    session: DBSession,
) -> ProjectRepository:
    return ProjectRepository(session)


# Зависимость, которая возвращает сервис
async def get_project_service(
    repo: Annotated[ProjectRepository, Depends(get_project_repository)],
) -> ProjectService:
    return ProjectService(repo)
