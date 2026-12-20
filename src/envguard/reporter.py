from pathlib import Path
from envguard.models import ScanReport
from envguard.report_renderer import render_json, render_terminal, write_html_dashboard


def _to_payload(report: ScanReport) -> tuple[str, dict[str, int], list[dict[str, str]]]:
    title = f"EnvGuard Report - {report.root}"
    errors = sum(1 for f in report.findings if f.severity == "error")
    warnings = sum(1 for f in report.findings if f.severity == "warning")
    metrics = {
        "References": len(report.references),
        "Template Entries": len(report.entries),
        "Errors": errors,
        "Warnings": warnings,
    }
    rows = [
        {
            "Severity": f.severity.upper(),
            "Code": f.code,
            "Key": f.key,
            "Location": f"{f.path}:{f.line}" if f.path and f.line else (str(f.path) if f.path else "-"),
            "Message": f.message,
        }
        for f in report.findings
    ]
    return title, metrics, rows


def format_terminal(report: ScanReport) -> str:
    return render_terminal(*_to_payload(report))


def format_json(report: ScanReport) -> str:
    return render_json(*_to_payload(report))


def write_html_report(report: ScanReport, out_path: Path) -> None:
    title, metrics, rows = _to_payload(report)
    write_html_dashboard(title, metrics, rows, out_path)
