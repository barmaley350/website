from fastapi import APIRouter
from sqlalchemy import desc, func, select

from app.apps.categories.models import Category
from app.apps.geos.models import Geo
from app.apps.projects.models import Project
from app.apps.stats.schemas import StatResponse
from app.core.dependencies import DBSession

router = APIRouter(prefix="/api/v1", tags=["Stats"])


@router.get("/stats/", response_model=StatResponse)
async def get_stats(
    db: DBSession,
):
    stmt = (
        select(
            Geo.name,
            func.count(Project.id).label("project_count"),
        )
        .join(Project, Geo.id == Project.geo_id)  # INNER JOIN
        .group_by(Geo.id)  # группируем по городу
        .order_by(desc("project_count"))
        .limit(5)
    )

    result = await db.execute(stmt)
    geos = result.all()

    geos_stats = [{"geo": geo.name, "count": geo.project_count} for geo in geos]

    #
    stmt = (
        select(
            Category.name,  # или Category.id, если нужно
            func.count(Project.id).label("project_count"),
        )
        .join(Category, Project.category_id == Category.id)  # INNER JOIN
        .group_by(Category.id)  # группируем по городу
        .order_by(desc("project_count"))
        .limit(5)
    )

    result = await db.execute(stmt)
    categories = result.all()
    categories_stats = [
        {"category": category.name, "count": category.project_count}
        for category in categories
    ]

    return {
        "geos": geos_stats,
        "categories": categories_stats,
    }
