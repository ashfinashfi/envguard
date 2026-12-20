"""Single-file parsers for environment variable references."""

import ast
import re
from pathlib import Path

from .models import EnvRef

_NAME = r"[A-Za-z_][A-Za-z0-9_]*"
_PY = re.compile(
    r"""\bos\.(?:(?:getenv|environ\.get)\s*\(\s*|environ\s*\[\s*)["']([A-Za-z_]\w*)["']"""
)
_JS = re.compile(
    rf"""\b(?:process\.env|import\.meta\.env)(?:\.({_NAME})|\[\s*["']({_NAME})["']\s*\])"""
)
_YAML_EXPR = re.compile(rf"\$\{{\{{\s*(env|vars)\.({_NAME})\s*\}}\}}")
_DOCKER_INSTRUCTION = re.compile(r"\s*(ENV|ARG)\s+(.+)", re.IGNORECASE)
_DOCKER_ARG = re.compile(rf"({_NAME})(?:=|\s|$)")
_DOCKER_ENV = re.compile(rf"(?:^|\s)({_NAME})=")
_YAML_KEY = re.compile(rf"({_NAME})\s*:")
_YAML_ENV = re.compile(r"environment:\s*(?:#.*)?$")


def _is_environ(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "environ"
        and isinstance(node.value, ast.Name)
        and node.value.id == "os"
    )


def parse_python_refs(path: Path) -> list[EnvRef]:
    """Find literal os environment references, falling back on invalid syntax."""
    text = path.read_text(encoding="utf-8-sig")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [
            EnvRef(m[1], path, n, "python")
            for n, line in enumerate(text.splitlines(), 1)
            for m in _PY.finditer(line)
        ]
    refs: list[EnvRef] = []
    for node in ast.walk(tree):
        key: ast.AST | None = None
        if isinstance(node, ast.Subscript) and _is_environ(node.value):
            key = node.slice
        elif isinstance(node, ast.Call) and node.args:
            func = node.func
            if isinstance(func, ast.Attribute) and (
                (func.attr == "getenv" and isinstance(func.value, ast.Name) and func.value.id == "os")
                or (func.attr == "get" and _is_environ(func.value))
            ):
                key = node.args[0]
        if isinstance(key, ast.Constant) and isinstance(key.value, str):
            refs.append(EnvRef(key.value, path, node.lineno, "python"))
    return sorted(refs, key=lambda ref: ref.line)


def parse_js_refs(path: Path) -> list[EnvRef]:
    """Find literal JavaScript environment references."""
    return [
        EnvRef(m[1] or m[2], path, n, "javascript")
        for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1)
        for m in _JS.finditer(line)
    ]


def parse_dockerfile_refs(path: Path) -> list[EnvRef]:
    """Find ENV assignments and ARG declarations on instruction lines."""
    refs: list[EnvRef] = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        match = _DOCKER_INSTRUCTION.match(line)
        if not match:
            continue
        if match[1].upper() == "ARG":
            key = _DOCKER_ARG.match(match[2])
            if key:
                refs.append(EnvRef(key[1], path, n, "dockerfile"))
        else:
            for key in _DOCKER_ENV.finditer(match[2]):
                refs.append(EnvRef(key[1], path, n, "dockerfile"))
    return refs


def parse_yaml_refs(path: Path) -> list[EnvRef]:
    """Find GitHub expressions and simple environment mapping keys."""
    refs: list[EnvRef] = []
    env_indent: int | None = None
    child_indent: int | None = None
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        if env_indent is not None and indent <= env_indent:
            env_indent = child_indent = None
        if env_indent is not None:
            if child_indent is None:
                child_indent = indent
            key = _YAML_KEY.match(stripped)
            if key and indent == child_indent:
                refs.append(EnvRef(key[1], path, n, "yaml"))
        if _YAML_ENV.match(stripped):
            env_indent, child_indent = indent, None
        for expr in _YAML_EXPR.finditer(line):
            refs.append(EnvRef(expr[2], path, n, "yaml"))
    return refs
