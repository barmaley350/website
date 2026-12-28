"""SQLAlchemy models for the comments domain.

Defines the comment model attached to projects and written by users.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Project, User


class Comment(Base):
    """Comment left by a user on a project.

    Attributes:
        id: Unique comment identifier.
        content: Comment text.
        user_id: Identifier of the comment author.
        project_id: Identifier of the commented project.
        created_at: Date and time when the comment was created.
        project: Project the comment belongs to.
        user: Author of the comment.

    """

    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id"), nullable=False
    )
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False)

    # Связи
    project: Mapped[Project] = relationship(back_populates="comments")
    user: Mapped[User] = relationship(back_populates="comments")
