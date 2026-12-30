from eralchemy import render_er
from eralchemy.cst import dot_crowfoot, dot_digraph, dot_star_primary, dot_top_down

import app.apps.models  # noqa: F401  # импортируем все модели
from app.db.base import Base  # ваш декларативный Base

dot_crowfoot()  # связи в нотации «вороньи лапки» вместо стрелок
dot_star_primary()  # первичные ключи звёздочкой, а не подчёркиванием
# dot_top_down()  # вертикальная раскладка вместо горизонтальной по умолчанию
dot_digraph()

render_er(
    Base,
    "docs/assests/erd.png",
    # title="Схема БД fastapi-backend",
    sort_mode="original",
    # include_tables=["projects", "comments"],
)
