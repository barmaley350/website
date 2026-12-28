"""SQLAlchemy models for the skills domain.

Defines skill entities and the association models linking skills to users
and projects.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.projects.models import Project
    from app.apps.users.models import User


class UserSkill(Base):
    """Association between a user and a skill.

    Attributes:
        user_id: Identifier of the user.
        skill_id: Identifier of the skill.
        user: User linked to the skill.
        skill: Skill possessed by the user.

    """

    __tablename__ = "users_skills"
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )

    # Связи к основным сущностям
    user: Mapped[User] = relationship(back_populates="skills")
    skill: Mapped[Skill] = relationship(back_populates="user_skills")


class ProjectSkill(Base):
    """Association between a project and a skill.

    Attributes:
        project_id: Identifier of the project.
        skill_id: Identifier of the skill.
        project: Project that requires the skill.
        skill: Skill required by the project.

    """

    __tablename__ = "projects_skills"
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )

    project: Mapped[Project] = relationship(back_populates="skills")
    skill: Mapped[Skill] = relationship(back_populates="project_skills")


class Skill(Base):
    """Skill that users possess and projects require.

    Attributes:
        id: Unique skill identifier.
        name: Unique skill name.
        user_skills: Users that possess the skill.
        project_skills: Projects that require the skill.

    """

    __tablename__ = "skills"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)

    user_skills: Mapped[list[UserSkill]] = relationship(
        back_populates="skill", cascade="all, delete-orphan", passive_deletes=True
    )
    project_skills: Mapped[list[ProjectSkill]] = relationship(
        back_populates="skill", cascade="all, delete-orphan", passive_deletes=True
    )
