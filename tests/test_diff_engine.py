from pathlib import Path

from envguard.diff_engine import diff_key_sets
from envguard.models import EnvEntry, EnvRef


def test_diff_key_sets() -> None:
    path = Path("example")
    refs = [EnvRef(key, path, 1, "python") for key in ["Z", "A", "Z", "B"]]
    entries = [EnvEntry(key, "", path, 1) for key in ["D", "B", "C", "D"]]
    assert diff_key_sets(refs, entries) == (["A", "Z"], ["C", "D"])


def test_empty_and_matching_keys() -> None:
    path = Path("example")
    assert diff_key_sets([], []) == ([], [])
    assert diff_key_sets(
        [EnvRef("A", path, 1, "python")], [EnvEntry("A", "value", path, 1)]
    ) == ([], [])
