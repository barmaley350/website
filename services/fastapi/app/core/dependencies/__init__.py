"""FastAPI dependency providers, grouped by infrastructure resource.

Modules are named after the resource they provide (``database``), while the
``core_dependencies`` package keeps the stateful containers. Import from this
package, not from its modules, so the public surface stays stable.
"""

from app.core.dependencies.database import DBSession, db, get_engine, get_session
from app.core.dependencies.lifecycle import dispose_all

__all__ = ["DBSession", "db", "dispose_all", "get_engine", "get_session"]
