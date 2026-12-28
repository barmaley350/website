"""SQLAlchemy models for the geos domain.

Defines the geographic location model referenced by projects.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Project


class Geo(Base):
    """Geographic location of a project.

    Attributes:
        id: Unique location identifier.
        name: Unique location name.
        projects: Projects located in this place.

    """

    __tablename__ = "geos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    projects: Mapped[list[Project]] = relationship("Project", back_populates="geo")
