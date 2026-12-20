"""Data models for environment variable drift reports."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal


@dataclass(frozen=True, slots=True)
class EnvRef:
    """An environment variable reference in a source file."""

    key: str
    path: Path
    line: int
    source: str


@dataclass(frozen=True, slots=True)
class EnvEntry:
    """An entry in an environment template."""

    key: str
    value: str
    path: Path
    line: int


@dataclass(frozen=True, slots=True)
class Finding:
    """A discrepancy found during a scan."""

    code: str
    severity: Literal["error", "warning"]
    key: str
    message: str
    path: Path | None = None
    line: int | None = None


@dataclass(slots=True)
class ScanReport:
    """The results of scanning a repository."""

    root: Path
    references: list[EnvRef] = field(default_factory=list)
    entries: list[EnvEntry] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        """Return whether any finding has error severity."""
        return any(finding.severity == "error" for finding in self.findings)
