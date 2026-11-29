"""Module boundaries from the technical blueprint, checked automatically."""

import ast
from pathlib import Path

from app.main import create_app
from tests.conftest import make_settings

APP = Path(__file__).parents[1] / "app"
# What one module may import from another.
PUBLIC = {"public", "dependencies", "router"}


def imports(path: Path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.module:
            yield node.module, [alias.name for alias in node.names]
        elif isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, []


def test_core_and_infrastructure_do_not_depend_on_modules():
    offenders = [
        f"{path.relative_to(APP)} imports {module}"
        for layer in ("core", "infrastructure", "shared")
        for path in (APP / layer).rglob("*.py")
        for module, _ in imports(path)
        if module.startswith("app.modules")
    ]
    assert offenders == []


def test_modules_use_only_each_others_public_interface():
    offenders = []
    for path in (APP / "modules").rglob("*.py"):
        own = path.relative_to(APP / "modules").parts[0]
        for module, names in imports(path):
            parts = module.split(".")
            if parts[:2] != ["app", "modules"]:
                continue
            if len(parts) == 2:
                # `from app.modules import audit` uses the package's public API.
                continue
            if parts[2] == own:
                continue
            reached = parts[3:] or names
            if not set(reached) <= PUBLIC:
                offenders.append(f"{own}: {module} {names}")
    assert offenders == []


# Layering inside a module, from technical blueprint section 4:
# routers handle HTTP, services own use cases, repositories handle persistence.

QUERY_BUILDERS = {"select", "insert", "update", "delete", "text", "tuple_"}
# Session methods that read or write rows. Services may add and commit.
SESSION_QUERIES = {"scalar", "scalars", "execute", "get"}
MODULE_DIRS = sorted(
    p for p in (APP / "modules").iterdir() if (p / "__init__.py").exists()
)


def files(*names: str):
    for module in MODULE_DIRS:
        for name in names:
            if (path := module / name).exists():
                yield path


def label(path: Path) -> str:
    return str(path.relative_to(APP / "modules"))


def test_only_repositories_build_or_run_queries():
    offenders = []
    for path in (APP / "modules").rglob("*.py"):
        if path.name in {"repository.py", "models.py"}:
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module == "sqlalchemy":
                used = QUERY_BUILDERS & {a.name for a in node.names}
                if used:
                    offenders.append(f"{label(path)} imports {sorted(used)}")
            if (
                isinstance(node, ast.Attribute)
                and node.attr in SESSION_QUERIES
                and isinstance(node.value, (ast.Name, ast.Attribute))
                and getattr(node.value, "id", getattr(node.value, "attr", "")) == "db"
            ):
                offenders.append(f"{label(path)}:{node.lineno} calls db.{node.attr}")
    assert offenders == []


def test_routers_use_no_models_or_repositories():
    offenders = [
        f"{label(path)} imports {module}"
        for path in files("router.py", "me_router.py")
        for module, names in imports(path)
        if module.split(".")[-1] in {"models", "repository"}
        or {"models", "repository"} & set(names)
    ]
    assert offenders == []


def test_api_schemas_live_in_schemas_files():
    offenders = []
    for path in files("router.py", "me_router.py", "service.py"):
        for node in ast.parse(path.read_text()).body:
            if not isinstance(node, ast.ClassDef):
                continue
            bases = {ast.unparse(b).split(".")[-1] for b in node.bases}
            if bases & {"BaseModel", "Input", "Output", "ProjectRecordOut", "Request"}:
                offenders.append(f"{label(path)} defines {node.name}")
    assert offenders == []


def test_routers_only_translate_http():
    """No transactions or audit writes: those belong to a service."""
    offenders = []
    for path in files("router.py", "me_router.py"):
        source = path.read_text()
        offenders += [
            f"{label(path)} uses {marker}"
            for marker in (".commit(", "db.add(", ".rollback(", "audit.record")
            if marker in source
        ]
    assert offenders == []


def test_api_type_names_do_not_depend_on_file_paths() -> None:
    """Two schemas with one name get their module path in the public contract."""
    # Explicit settings: this must not depend on a local `.env` file.
    schemas = create_app(make_settings()).openapi()["components"]["schemas"]
    assert [name for name in schemas if name.startswith("app__")] == []


def test_only_repositories_use_query_helpers() -> None:
    """These helpers run queries, so calling one is repository work."""
    helpers = {"get_or_404", "paginate", "next_number"}
    offenders = [
        f"{label(path)} imports {sorted(helpers & set(names))}"
        for path in (APP / "modules").rglob("*.py")
        if path.name != "repository.py"
        for module, names in imports(path)
        if module == "app.shared.db" and helpers & set(names)
    ]
    assert offenders == []
