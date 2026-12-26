from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.settings import Base


class Category(Base):
    """Категория товаров или услуг.

    Attributes:
        id: Уникальный идентификатор категории.
        name: Уникальное название категории.
        description: Описание категории (необязательно).

    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
