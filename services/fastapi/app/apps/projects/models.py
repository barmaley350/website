"""SQLAlchemy models for the projects domain.

Defines the project and project team models along with an event listener
that generates a unique project slug before insert.

"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from slugify import slugify
from sqlalchemy import (
    Boolean,
    Connection,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    event,
    select,
    true,
)
from sqlalchemy.orm import Mapped, Mapper, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.categories.models import Category
    from app.apps.comments.models import Comment
    from app.apps.geos.models import Geo
    from app.apps.skills.models import ProjectSkill
    from app.apps.stages.models import Stage
    from app.apps.users.models import User


class ProjectTeam(Base):
    """Project team member model.

    Attributes:
        project_id: Identifier of the project.
        user_id: Identifier of the user.
        user: User who is a member of the team.
        project: Project the user belongs to.

    """

    __tablename__ = "projects_teams"
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )

    # Связи к основным сущностям
    user: Mapped[User] = relationship(back_populates="teams")
    project: Mapped[Project] = relationship(back_populates="teams")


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

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    description_full: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id"), nullable=False, index=True
    )
    geo_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("geos.id"), nullable=False, index=True
    )
    stage_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stages.id"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        # колонка в БД — timestamp без tz, поэтому храним наивный UTC
        DateTime,
        nullable=False,
        index=True,
        default=lambda: datetime.now(UTC).replace(tzinfo=None),
    )
    slug: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False, index=True
    )

    skills: Mapped[list[ProjectSkill]] = relationship(
        back_populates="project", cascade="all, delete-orphan", passive_deletes=True
    )
    teams: Mapped[list[ProjectTeam]] = relationship(
        back_populates="project", cascade="all, delete-orphan", passive_deletes=True
    )
    user: Mapped[User] = relationship("User", back_populates="projects")
    category: Mapped[Category] = relationship("Category", back_populates="projects")
    geo: Mapped[Geo] = relationship("Geo", back_populates="projects")
    stage: Mapped[Stage] = relationship("Stage", back_populates="projects")
    comments: Mapped[list[Comment]] = relationship(
        "Comment",
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


# Событие для автоматической генерации slug
@event.listens_for(Project, "before_insert")
def generate_slug(
    _mapper: Mapper[Any], connection: Connection, target: Project
) -> None:
    """Generate a unique project slug when it was not set manually.

    Args:
        _mapper: SQLAlchemy mapper bound to the event.
        connection: Connection used for the current operation.
        target: ``Project`` instance being persisted.

    """
    if target.slug:
        return
    generated: set[str] = connection.info.setdefault("_generated_project_slugs", set())
    base = slugify(target.title)[:110].strip("-") or "project"
    slug = base
    suffix = 1
    while (
        slug in generated
        or connection.execute(select(Project.id).where(Project.slug == slug)).first()
        is not None
    ):
        suffix += 1
        slug = f"{base}-{suffix}"
    generated.add(slug)
    target.slug = slug
