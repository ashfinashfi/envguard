"""Parse simple environment files."""

from pathlib import Path
import re

from .models import EnvEntry

_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")


def _parse_value(raw: str) -> str | None:
    raw = raw.strip()
    if raw.startswith(("'", '"')):
        quote = raw[0]
        escaped = False
        chars: list[str] = []
        for index, char in enumerate(raw[1:], 1):
            if escaped:
                if char not in (quote, "\\"):
                    chars.append("\\")
                chars.append(char)
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                remainder = raw[index + 1:].strip()
                return "".join(chars) if not remainder or remainder.startswith("#") else None
            else:
                chars.append(char)
        return None
    return re.split(r"\s+#", raw, maxsplit=1)[0].rstrip() if not raw.startswith("#") else ""


def parse_env_file(path: Path) -> list[EnvEntry]:
    """Read assignments with one-based lines, skipping malformed lines.

    File access and decoding errors propagate to the caller.
    """
    entries: list[EnvEntry] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        line = re.sub(r"^export\s+", "", line, count=1)
        key, separator, raw = line.partition("=")
        key = key.strip()
        if not separator or not _KEY.fullmatch(key):
            continue
        value = _parse_value(raw)
        if value is not None:
            entries.append(EnvEntry(key, value, path, line_number))
    return entries
