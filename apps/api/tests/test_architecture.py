"""Module boundaries from the technical blueprint, checked automatically."""

import ast
from pathlib import Path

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
