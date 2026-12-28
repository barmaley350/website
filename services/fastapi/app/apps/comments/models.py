"""SQLAlchemy models for the comments domain.

Defines the comment model attached to projects and written by users.

"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.projects.models import Project
    from app.apps.users.models import User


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

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        # колонка в БД — timestamp без tz, поэтому храним наивный UTC
        DateTime,
        nullable=False,
        index=True,
        default=lambda: datetime.now(UTC).replace(tzinfo=None),
    )

    # Связи
    project: Mapped[Project] = relationship(back_populates="comments")
    user: Mapped[User] = relationship(back_populates="comments")
