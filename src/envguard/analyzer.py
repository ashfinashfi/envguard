from pathlib import Path
from envguard.diff_engine import diff_key_sets
from envguard.env_parser import parse_env_file
from envguard.models import Finding, ScanReport
from envguard.scanner import scan_directory


def analyze_repo(root: Path) -> ScanReport:
    refs = scan_directory(root)
    example_path = root / ".env.example"
    entries = parse_env_file(example_path) if example_path.exists() else []
    only_in_refs, only_in_entries = diff_key_sets(refs, entries)

    ref_by_key = {ref.key: ref for ref in refs}
    entry_by_key = {entry.key: entry for entry in entries}
    findings: list[Finding] = []

    for key in only_in_refs:
        ref = ref_by_key[key]
        findings.append(
            Finding(
                code="MISSING_IN_EXAMPLE",
                severity="error",
                key=key,
                message=f"Referenced in {ref.path.name}:{ref.line} but missing from .env.example",
                path=ref.path,
                line=ref.line,
            )
        )

    for key in only_in_entries:
        entry = entry_by_key[key]
        findings.append(
            Finding(
                code="UNUSED_IN_EXAMPLE",
                severity="warning",
                key=key,
                message="Defined in .env.example but not referenced in code",
                path=entry.path,
                line=entry.line,
            )
        )

    for entry in entries:
        if entry.value.strip():
            findings.append(
                Finding(
                    code="NON_EMPTY_TEMPLATE_VALUE",
                    severity="warning",
                    key=entry.key,
                    message="Template entry has a non-empty value; consider leaving blank (KEY=)",
                    path=entry.path,
                    line=entry.line,
                )
            )

    return ScanReport(root=root, references=refs, entries=entries, findings=findings)


def fix_env_example(root: Path, dry_run: bool = False) -> list[str]:
    report = analyze_repo(root)
    missing = sorted({f.key for f in report.findings if f.code == "MISSING_IN_EXAMPLE"})
    if not missing or dry_run:
        return missing

    example_path = root / ".env.example"
    existing = example_path.read_text(encoding="utf-8") if example_path.exists() else ""
    addition = "\n# Added by envguard\n" + "".join(f"{key}=\n" for key in missing)
    example_path.write_text(existing.rstrip("\n") + addition, encoding="utf-8")
    return missing
