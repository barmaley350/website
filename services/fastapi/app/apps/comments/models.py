from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.settings import Base

if TYPE_CHECKING:
    from app.apps.models import Project, User


class Comment(Base):
    """Модель комментария.

    Attributes:
        id (int): Уникальный идентификатор комментария.
        content (str): Текстовое содержимое комментария.
        user_id (int): Идентификатор автора комментария.
        project_id (int): Идентификатор проекта, к которому относится комментарий.
        created_at (DateTime): Дата и время создания комментария.
        object (Project): Проект, к которому относится комментарий.
        user (User): Автор комментария.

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
    object: Mapped["Project"] = relationship("Project", backref="comments")
    user: Mapped["User"] = relationship("User", backref="comments")
