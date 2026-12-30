"""Registry that imports every SQLAlchemy model module.

Importing this module registers all mapped classes on the shared
declarative base. Model modules are discovered under
``app.apps.<domain>.models``, so a new domain does not require editing this
file.

Keep ``app/apps/<domain>/__init__.py`` free of side effects: discovery
imports those packages to locate their ``models`` module.

"""

import importlib
import importlib.util
import pkgutil

import app.apps


def import_all_models() -> None:
    """Import every existing ``app.apps.<domain>.models`` module.

    The import is performed for its side effect: each mapped class
    registers itself on the shared declarative base. Domains without a
    ``models`` module are skipped.

    """
    package = app.apps
    prefix = f"{package.__name__}."
    module_names = sorted(
        f"{info.name}.models"
        for info in pkgutil.iter_modules(package.__path__, prefix=prefix)
        if info.ispkg
    )
    for module_name in module_names:
        if importlib.util.find_spec(module_name) is not None:
            importlib.import_module(module_name)


import_all_models()
