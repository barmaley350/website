"""SQLAlchemy models for the categories domain.

Defines the category model used to classify projects.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Project


class Category(Base):
    """Project category.

    Attributes:
        id: Unique category identifier.
        name: Unique category name.
        description: Optional category description.
        projects: Projects classified under this category.

    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)

    projects: Mapped[list[Project]] = relationship("Project", back_populates="category")
