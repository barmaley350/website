from __future__ import annotations

from typing import TYPE_CHECKING

from slugify import slugify
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, event
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Category, Geo, ProjectSkill, Stage, User


class ProjectTeam(Base):
    """Модель участника команды проекта.

    Attributes:
        project_id: Идентификатор проекта.
        user_id: Идентификатор пользователя.
        user: Пользователь, являющийся участником команды.
        project: Проект, в команду которого входит пользователь.

    """

    __tablename__ = "projects_teams"
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)

    # Связи к основным сущностям
    user: Mapped[User] = relationship(back_populates="teams")
    project: Mapped[Project] = relationship(back_populates="teams")


# FIX description_full -> False
class Project(Base):
    """Модель проекта.

    Attributes:
        id: Уникальный идентификатор проекта.
        title: Название проекта.
        description: Краткое описание проекта.
        description_full: Полное описание проекта.
        is_active: Флаг активности проекта.
        category_id: Идентификатор категории проекта.
        geo_id: Идентификатор геолокации проекта.
        stage_id: Идентификатор стадии проекта.
        user_id: Идентификатор автора проекта.
        created_at: Дата и время создания проекта.
        slug: Уникальный URL-совместимый идентификатор проекта.
        skills: Список навыков, требуемых для проекта.
        teams: Список участников команды проекта.
        user: Автор проекта.
        category: Категория проекта.
        geo: Геолокация проекта.
        stage: Стадия проекта.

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
    user: Mapped[User] = relationship("User", backref="projects")
    category: Mapped[Category] = relationship("Category", backref="projects")
    geo: Mapped[Geo] = relationship("Geo", backref="projects")
    stage: Mapped[Stage] = relationship("Stage", backref="projects")


# TODO Подумать как сделать slug уникальным
# Событие для автоматической генерации slug
@event.listens_for(Project, "before_insert")
@event.listens_for(Project, "before_update")
def generate_slug(mapper, connection, target):
    if not target.slug:  # если slug не задан вручную
        target.slug = slugify(target.title)
