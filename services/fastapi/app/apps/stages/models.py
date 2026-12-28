"""SQLAlchemy models for the stages domain.

Defines the project stage model describing how far a project has progressed.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Project


class Stage(Base):
    """Development stage of a project.

    Attributes:
        id: Unique stage identifier.
        name: Unique stage name.
        description: Optional stage description.
        projects: Projects currently at this stage.

    """

    __tablename__ = "stages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)

    projects: Mapped[list[Project]] = relationship("Project", back_populates="stage")
