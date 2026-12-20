from pathlib import Path

import pytest

from envguard.env_parser import parse_env_file


def test_parse_env_file(tmp_path: Path) -> None:
    path = tmp_path / ".env"
    path.write_text(
        '# comment\n\nexport A=hello # note\nB=\nC="a # b" # note\n'
        "D='two words'\nE=value#suffix\nF=# comment\nG=a=b\n",
        encoding="utf-8",
    )
    entries = parse_env_file(path)
    assert [(e.key, e.value, e.line) for e in entries] == [
        ("A", "hello", 3), ("B", "", 4), ("C", "a # b", 5),
        ("D", "two words", 6), ("E", "value#suffix", 7),
        ("F", "", 8), ("G", "a=b", 9),
    ]
    assert all(entry.path == path for entry in entries)


def test_skips_malformed_lines(tmp_path: Path) -> None:
    path = tmp_path / ".env"
    path.write_text('bad\n1BAD=x\nOPEN="unfinished\nGOOD=yes\n', encoding="utf-8")
    assert [(entry.key, entry.line) for entry in parse_env_file(path)] == [("GOOD", 4)]


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        parse_env_file(tmp_path / "missing")
