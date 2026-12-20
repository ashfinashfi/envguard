from pathlib import Path
from envguard.models import EnvRef
from envguard.parsers import (
    parse_dockerfile_refs,
    parse_js_refs,
    parse_python_refs,
    parse_yaml_refs,
)

SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__"}

def scan_directory(root: Path) -> list[EnvRef]:
    refs: list[EnvRef] = []
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix == ".py":
            refs.extend(parse_python_refs(path))
        elif path.suffix in {".js", ".ts", ".jsx", ".tsx"}:
            refs.extend(parse_js_refs(path))
        elif path.name == "Dockerfile" or path.name.startswith("Dockerfile."):
            refs.extend(parse_dockerfile_refs(path))
        elif path.suffix in {".yml", ".yaml"}:
            refs.extend(parse_yaml_refs(path))
    return refs
