"""Aggregated SQLAlchemy models of the application.

Imports every ORM model so that a single import registers all mappers on
the shared declarative base.

"""

from app.apps.categories.models import Category
from app.apps.comments.models import Comment
from app.apps.geos.models import Geo
from app.apps.projects.models import Project, ProjectTeam
from app.apps.skills.models import ProjectSkill, Skill, UserSkill
from app.apps.stages.models import Stage
from app.apps.users.models import User

__all__ = [
    "Category",
    "Comment",
    "Geo",
    "Project",
    "ProjectSkill",
    "ProjectTeam",
    "Skill",
    "Stage",
    "User",
    "UserSkill",
]
