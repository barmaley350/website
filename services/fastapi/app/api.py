"""Application API composition root.

Collects domain routers under the single versioned prefix, so
``app.main`` only includes one router. Domain routers declare their own
sub-prefix and tags.
"""

from fastapi import APIRouter

from app.apps.main.routers import router as index_router
from app.apps.projects.routers import router as projects_router
from app.apps.stats.routers import router as stats_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(projects_router)
api_router.include_router(index_router)
api_router.include_router(stats_router)

__all__ = ["api_router"]
