"""align models and schema: cascades, constraints, indexes

Revision ID: b7f3a1c9d4e2
Revises: eccc9b7164f8
Create Date: 2026-12-28 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b7f3a1c9d4e2"
down_revision: Union[str, Sequence[str], None] = "eccc9b7164f8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# FK, которые должны удалять зависимые строки вместе с родителем.
# projects.category_id/geo_id/stage_id/user_id сознательно оставлены
# без ON DELETE: удаление категории не должно сносить проекты.
CASCADE_FKS = (
    ("comments", "comments_user_id_fkey", "user_id", "users", "id"),
    ("comments", "comments_project_id_fkey", "project_id", "projects", "id"),
    (
        "projects_teams",
        "projects_teams_project_id_fkey",
        "project_id",
        "projects",
        "id",
    ),
    ("projects_teams", "projects_teams_user_id_fkey", "user_id", "users", "id"),
    (
        "projects_skills",
        "projects_skills_project_id_fkey",
        "project_id",
        "projects",
        "id",
    ),
    (
        "projects_skills",
        "projects_skills_skill_id_fkey",
        "skill_id",
        "skills",
        "id",
    ),
    ("users_skills", "users_skills_user_id_fkey", "user_id", "users", "id"),
    ("users_skills", "users_skills_skill_id_fkey", "skill_id", "skills", "id"),
)

# Первичный ключ уже индексирован, эти индексы дублируют ix_*_pkey.
REDUNDANT_PK_INDEXES = (
    ("ix_categories_id", "categories"),
    ("ix_comments_id", "comments"),
    ("ix_geos_id", "geos"),
    ("ix_projects_id", "projects"),
    ("ix_stages_id", "stages"),
    ("ix_users_id", "users"),
)

# PostgreSQL не индексирует FK автоматически.
NEW_INDEXES = (
    ("ix_projects_category_id", "projects", "category_id"),
    ("ix_projects_geo_id", "projects", "geo_id"),
    ("ix_projects_stage_id", "projects", "stage_id"),
    ("ix_projects_user_id", "projects", "user_id"),
    ("ix_projects_created_at", "projects", "created_at"),
    ("ix_comments_project_id", "comments", "project_id"),
    ("ix_comments_created_at", "comments", "created_at"),
)


def upgrade() -> None:
    """Upgrade schema."""
    # Заполняем NULL перед ужесточением NOT NULL.
    op.execute("UPDATE projects SET slug = 'project-' || id WHERE slug IS NULL")
    op.execute("UPDATE skills SET name = 'skill-' || id WHERE name IS NULL")
    op.execute(
        "UPDATE projects SET stage_id = (SELECT min(id) FROM stages) "
        "WHERE stage_id IS NULL AND EXISTS (SELECT 1 FROM stages)"
    )

    op.alter_column(
        "projects",
        "slug",
        existing_type=sa.String(length=120),
        nullable=False,
    )
    op.alter_column(
        "skills",
        "name",
        existing_type=sa.String(),
        nullable=False,
    )
    op.alter_column(
        "projects",
        "stage_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    # Длинные тексты — TEXT, а не неограниченный VARCHAR.
    op.alter_column("projects", "description", type_=sa.Text())
    op.alter_column("projects", "description_full", type_=sa.Text())

    # default=True в модели работает только на стороне Python.
    op.alter_column("projects", "is_active", server_default=sa.true())
    op.alter_column("users", "is_active", server_default=sa.true())

    # Уникальность публичного идентификатора обеспечивает slug.
    op.drop_constraint("projects_title_key", "projects", type_="unique")

    for table, name, column, ref_table, ref_column in CASCADE_FKS:
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(
            name, table, ref_table, [column], [ref_column], ondelete="CASCADE"
        )

    for name, table in REDUNDANT_PK_INDEXES:
        op.drop_index(name, table_name=table)

    for name, table, column in NEW_INDEXES:
        op.create_index(name, table, [column])


def downgrade() -> None:
    """Downgrade schema."""
    for name, table, _column in NEW_INDEXES:
        op.drop_index(name, table_name=table)

    for name, table in REDUNDANT_PK_INDEXES:
        op.create_index(name, table, ["id"], unique=False)

    for table, name, column, ref_table, ref_column in CASCADE_FKS:
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(name, table, ref_table, [column], [ref_column])

    # Упадёт, если после upgrade появились проекты с одинаковым title.
    op.create_unique_constraint("projects_title_key", "projects", ["title"])

    op.alter_column("users", "is_active", server_default=None)
    op.alter_column("projects", "is_active", server_default=None)

    op.alter_column("projects", "description_full", type_=sa.String(), nullable=True)
    op.alter_column("projects", "description", type_=sa.String())
    op.alter_column(
        "projects",
        "stage_id",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.alter_column(
        "skills",
        "name",
        existing_type=sa.String(),
        nullable=True,
    )
    op.alter_column(
        "projects",
        "slug",
        existing_type=sa.String(length=120),
        nullable=True,
    )
