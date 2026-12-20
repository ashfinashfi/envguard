"""Compare referenced and documented environment keys."""

from .models import EnvEntry, EnvRef


def diff_key_sets(refs: list[EnvRef], entries: list[EnvEntry]) -> tuple[list[str], list[str]]:
    """Return sorted unique keys exclusive to references and entries, respectively."""
    ref_keys = {ref.key for ref in refs}
    entry_keys = {entry.key for entry in entries}
    return sorted(ref_keys - entry_keys), sorted(entry_keys - ref_keys)
