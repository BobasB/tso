import ast
from pathlib import Path

import app.schemas as domain

BACKEND = Path(__file__).resolve().parents[2]


def test_public_domain_exports() -> None:
    assert len(domain.__all__) == len(set(domain.__all__))
    assert all(hasattr(domain, name) for name in domain.__all__)
    assert "Dataset" in domain.__all__
    assert "Profile" in domain.__all__
    assert "validate_dataset" in domain.__all__


def test_domain_and_engine_do_not_import_frameworks() -> None:
    schema_dir = BACKEND / "app" / "schemas"
    files = [path for path in schema_dir.rglob("*.py") if path.name != "health.py"]
    files.extend((BACKEND / "engine").rglob("*.py"))
    forbidden = (
        "fastapi",
        "sqlalchemy",
        "starlette",
        "app.api",
        "app.db",
        "app.models",
    )
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
                names.extend(f"{node.module}.{alias.name}" for alias in node.names)
            else:
                continue
            for name in names:
                assert not any(
                    name == prefix or name.startswith(f"{prefix}.")
                    for prefix in forbidden
                ), f"{path}:{node.lineno} imports {name}"
