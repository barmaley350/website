"""SQLAlchemy models for the projects domain.

Defines the project and project team models along with an event listener
that generates a project slug before insert and update.

"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from slugify import slugify
from sqlalchemy import Boolean, Connection, DateTime, ForeignKey, Integer, String, event
from sqlalchemy.orm import Mapped, Mapper, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Category, Comment, Geo, ProjectSkill, Stage, User


class ProjectTeam(Base):
    """Project team member model.

    Attributes:
        project_id: Identifier of the project.
        user_id: Identifier of the user.
        user: User who is a member of the team.
        project: Project the user belongs to.

    """

    __tablename__ = "projects_teams"
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)

    # Связи к основным сущностям
    user: Mapped[User] = relationship(back_populates="teams")
    project: Mapped[Project] = relationship(back_populates="teams")


# FIX description_full -> False
class Project(Base):
    """Project model.

    Attributes:
        id: Unique project identifier.
        title: Project title.
        description: Short project description.
        description_full: Full project description.
        is_active: Whether the project is active.
        category_id: Identifier of the project category.
        geo_id: Identifier of the project location.
        stage_id: Identifier of the project stage.
        user_id: Identifier of the project author.
        created_at: Date and time when the project was created.
        slug: Unique URL-friendly project identifier.
        skills: Skills required for the project.
        teams: Team members of the project.
        user: Author of the project.
        category: Category of the project.
        geo: Location of the project.
        stage: Stage of the project.
        comments: Comments left on the project.

    """

    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    description_full: Mapped[str] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id"), nullable=False
    )
    geo_id: Mapped[int] = mapped_column(Integer, ForeignKey("geos.id"), nullable=False)
    stage_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stages.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False)
    slug: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False, index=True
    )

    skills: Mapped[list[ProjectSkill]] = relationship(back_populates="project")
    teams: Mapped[list[ProjectTeam]] = relationship(back_populates="project")
    user: Mapped[User] = relationship("User", back_populates="projects")
    category: Mapped[Category] = relationship("Category", back_populates="projects")
    geo: Mapped[Geo] = relationship("Geo", back_populates="projects")
    stage: Mapped[Stage] = relationship("Stage", back_populates="projects")
    comments: Mapped[list[Comment]] = relationship("Comment", back_populates="project")


# TODO Подумать как сделать slug уникальным
# Событие для автоматической генерации slug
@event.listens_for(Project, "before_insert")
@event.listens_for(Project, "before_update")
def generate_slug(
    _mapper: Mapper[Any], _connection: Connection, target: Project
) -> None:
    """Generate the project slug when it was not set manually.

    Args:
        _mapper: SQLAlchemy mapper bound to the event.
        _connection: Connection used for the current operation.
        target: ``Project`` instance being persisted.

    """
    if not target.slug:  # если slug не задан вручную
        target.slug = slugify(target.title)
