from pathlib import Path

from envguard.parsers import (
    parse_dockerfile_refs,
    parse_js_refs,
    parse_python_refs,
    parse_yaml_refs,
)

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"


def test_python_fixture() -> None:
    refs = parse_python_refs(FIXTURE / "app.py")
    assert [(r.key, r.line) for r in refs] == [
        ("STRIPE_API_KEY", 2), ("DATABASE_URL", 3), ("DEBUG_MODE", 4)
    ]


def test_docker_fixture() -> None:
    refs = parse_dockerfile_refs(FIXTURE / "Dockerfile")
    assert [(r.key, r.line) for r in refs] == [
        ("APP_PORT", 2), ("MISSING_FROM_EXAMPLE", 3)
    ]


def test_python_fallback_and_get(tmp_path: Path) -> None:
    path = tmp_path / "sample.py"
    path.write_text('os.environ.get("A")\n', encoding="utf-8")
    assert [r.key for r in parse_python_refs(path)] == ["A"]
    path.write_text('os.environ.get("A")\ninvalid = (\n', encoding="utf-8")
    assert [r.key for r in parse_python_refs(path)] == ["A"]


def test_js_and_yaml(tmp_path: Path) -> None:
    js = tmp_path / "sample.js"
    js.write_text('process.env.A; process.env["B"]; import.meta.env.C;\n', encoding="utf-8")
    assert [r.key for r in parse_js_refs(js)] == ["A", "B", "C"]
    yaml = tmp_path / "sample.yml"
    yaml.write_text(
        'environment:\n  PORT: 8000\n  TOKEN: ${{ env.X }}\n'
        'next: ${{ vars.Y }}\n', encoding="utf-8"
    )
    assert [(r.key, r.line) for r in parse_yaml_refs(yaml)] == [
        ("PORT", 2), ("TOKEN", 3), ("X", 3), ("Y", 4)
    ]


def test_docker_args(tmp_path: Path) -> None:
    path = tmp_path / "Dockerfile"
    path.write_text("ARG BUILD\nENV A=1 B=2\n", encoding="utf-8")
    assert [r.key for r in parse_dockerfile_refs(path)] == ["BUILD", "A", "B"]


def test_empty_python(tmp_path: Path) -> None:
    path = tmp_path / "empty.py"
    path.write_bytes(b"")
    assert parse_python_refs(path) == []
