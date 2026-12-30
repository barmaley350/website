from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from app.apps.categories.models import Category
from app.apps.comments.models import Comment
from app.apps.geos.models import Geo
from app.apps.projects.models import Project, ProjectTeam
from app.apps.skills.models import ProjectSkill, Skill, UserSkill
from app.apps.stages.models import Stage
from app.apps.users.models import User


class ProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_comments_count(self, project_id: int) -> int:
        """Количество комментариев к объекту."""
        stmt = select(func.count(Comment.id)).where(Comment.project_id == project_id)
        return (await self.session.execute(stmt)).scalar() or 0

    async def get_similar_projects(
        self,
        obj: Project,
        limit: int = 3,
    ):
        """Похожие объекты (по городу, категории, транзакции, исключая текущий)."""
        comments_subq = (
            select(Comment.project_id, func.count(Comment.id).label("cnt"))
            .group_by(Comment.project_id)
            .subquery()
        )

        # Основной запрос с выбором всех нужных полей
        stmt = (
            select(
                Project,
                User,
                Geo,
                Category,
                func.coalesce(comments_subq.c.cnt, 0).label("comments_count"),
            )
            .join(User, Project.user_id == User.id)
            .join(Geo, Project.geo_id == Geo.id)
            .join(Category, Project.category_id == Category.id)
            .outerjoin(comments_subq, Project.id == comments_subq.c.project_id)
            .where(
                Project.geo_id == obj.geo_id,
                Project.category_id == obj.category_id,
                Project.id != obj.id,  # исключаем текущий объект
            )
            .limit(limit)
            .order_by(Project.created_at.desc())
        )

        return list((await self.session.execute(stmt)).mappings().all())

    async def get_projects_count(self, filters: dict[str, str] | None = None) -> int:
        """Общее количество объектов (с фильтром по категории, если указан)."""
        stmt = select(func.count(Project.id))
        stmt = self.make_filters(filters=filters, stmt=stmt)

        return (await self.session.execute(stmt)).scalar() or 0

    async def get_category_name_by_id(
        self, filters: dict[str, str] | None = None
    ) -> str | None:
        """Название категории по ID."""
        category_id = None
        if filters:
            category_id = filters.get("category_id", None)
        if category_id is None:
            return None

        stmt = select(Category.name).where(Category.id == category_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_projects(
        self,
        *,
        filters: dict[str, str],
        offset: int = 0,
        limit: int = 10,
    ):  # -> list[RowMapping]:
        """Возвращает список объектов с пагинацией.

        Возвращает список объектов с пагинацией фильтром по категории,
        отсортированных по created_at DESC, с числом комментариев.
        """
        # Подзапрос для подсчёта комментариев
        comments_subq = (
            select(Comment.project_id, func.count(Comment.id).label("cnt"))
            .group_by(Comment.project_id)
            .subquery()
        )

        # --- ПОДЗАПРОС ДЛЯ НАВЫКОВ ---
        user_skills_subq = (
            select(
                UserSkill.user_id,
                func.array_agg(Skill.name).label("user_skills"),
            )
            .join(Skill, UserSkill.skill_id == Skill.id)
            .group_by(UserSkill.user_id)
            .subquery()
        )
        # --- ПОДЗАПРОС ДЛЯ НАВЫКОВ ---
        project_skills_subq = (
            select(
                ProjectSkill.project_id,
                func.array_agg(Skill.name).label("project_skills"),
            )
            .join(Skill, ProjectSkill.skill_id == Skill.id)
            .group_by(ProjectSkill.project_id)
            .subquery()
        )
        stmt = (
            select(
                Project,
                User,
                Geo,
                Stage,
                Category,
                func.coalesce(comments_subq.c.cnt, 0).label("comments_count"),
                func.coalesce(user_skills_subq.c.user_skills, []).label("user_skills"),
                func.coalesce(project_skills_subq.c.project_skills, []).label(
                    "project_skills"
                ),
            )
            .join(User, Project.user_id == User.id)
            .join(Geo, Project.geo_id == Geo.id)
            .join(Stage, Project.stage_id == Stage.id)
            .join(Category, Project.category_id == Category.id)
            .outerjoin(comments_subq, Project.id == comments_subq.c.project_id)
            .outerjoin(user_skills_subq, User.id == user_skills_subq.c.user_id)
            .outerjoin(
                project_skills_subq,
                Project.id == project_skills_subq.c.project_id,
            )
            .order_by(Project.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        stmt = self.make_filters(filters=filters, stmt=stmt)
        rows = list((await self.session.execute(stmt)).mappings().all())

        result_rows = [{k.lower(): v for k, v in dict(row).items()} for row in rows]
        project_ids = [row["project"].id for row in result_rows]
        team_stmt = (
            select(
                ProjectTeam.project_id,
                User,
            )
            .join(User, ProjectTeam.user_id == User.id)
            .where(ProjectTeam.project_id.in_(project_ids))
        )
        team_result = await self.session.execute(team_stmt)

        # Группируем пользователей по project_id
        team_users_map: dict[int, list[User]] = {}
        for project_id, user in team_result:
            team_users_map.setdefault(project_id, []).append(user)

        # 3. Добавляем team_users в каждую строку
        for row_dict in result_rows:
            project_id = row_dict["project"].id
            users = team_users_map.get(project_id, [])
            row_dict["team_users"] = users  # теперь можно присваивать

        return result_rows

    async def get_project(
        self,
        *,
        obj: Project,
    ):  # -> RowMapping:
        """Возвращает список объектов с пагинацией.

        Возвращает список объектов с пагинацией фильтром по категории,
        отсортированных по created_at DESC, с числом комментариев.
        """
        # Подзапрос для подсчёта комментариев
        comments_count_subq = (
            select(func.count(Comment.id))
            .where(Comment.project_id == Project.id)
            .scalar_subquery()
        )
        user_skills_subq = (
            select(func.array_agg(Skill.name))
            .join(UserSkill, UserSkill.skill_id == Skill.id)
            .where(UserSkill.user_id == Project.user_id)
            .scalar_subquery()
            .label("user_skills")
        )
        project_skills_subq = (
            select(func.array_agg(Skill.name))
            .join(ProjectSkill, ProjectSkill.skill_id == Skill.id)
            .where(ProjectSkill.project_id == Project.id)
            .scalar_subquery()
            .label("project_skills")
        )

        stmt = (
            select(
                Project,
                User,
                Geo,
                Category,
                func.coalesce(comments_count_subq, 0).label("comments_count"),
                func.coalesce(user_skills_subq, []).label("user_skills"),
                func.coalesce(project_skills_subq, []).label("project_skills"),
            )
            .where(Project.id == obj.id)
            .join(User, Project.user_id == User.id)
            .join(Geo, Project.geo_id == Geo.id)
            .join(Category, Project.category_id == Category.id)
        )

        row = (await self.session.execute(stmt)).mappings().one()
        project = row["Project"]

        # Отдельный запрос для команды
        team_stmt = (
            select(User)
            .join(ProjectTeam, ProjectTeam.user_id == User.id)
            .where(ProjectTeam.project_id == project.id)
        )
        team_result = await self.session.execute(team_stmt)
        team_users = team_result.scalars().all()

        # Превращаем неизменяемый RowMapping в обычный dict
        result_dict = {k.lower(): v for k, v in dict(row).items()}
        result_dict["team_users"] = team_users

        return result_dict

    async def get_project_by_slug(self, project_slug: str) -> Project | NoResultFound:
        stmt = select(Project).where(Project.slug == project_slug)
        return (await self.session.execute(stmt)).scalar_one()

    def make_filters(
        self, *, filters: dict[str, str] | None = None, stmt: Select[Any]
    ) -> Select[Any]:
        if filters is not None:
            if filters.get("category_id") is not None:
                stmt = stmt.where(Project.category_id == filters.get("category_id"))
        return stmt
