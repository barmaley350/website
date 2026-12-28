"""SQLAlchemy models for the users domain.

Defines the user account model that owns projects, comments, skills and
project team memberships.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.comments.models import Comment
    from app.apps.projects.models import Project, ProjectTeam
    from app.apps.skills.models import UserSkill


class User(Base):
    """Registered user account.

    Attributes:
        id: Unique user identifier.
        username: Unique user login.
        email: Unique user email.
        phone: Unique user phone number.
        avatar_github: Optional GitHub avatar URL.
        description: Optional user bio.
        is_active: Whether the account is active.
        skills: Skills linked to the user.
        teams: Project team memberships of the user.
        projects: Projects authored by the user.
        comments: Comments written by the user.

    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    avatar_github: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )

    skills: Mapped[list[UserSkill]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    teams: Mapped[list[ProjectTeam]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    projects: Mapped[list[Project]] = relationship("Project", back_populates="user")
    comments: Mapped[list[Comment]] = relationship(
        "Comment",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
