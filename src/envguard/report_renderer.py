"""Standalone text, JSON and HTML report formatting."""

import html
import json
from pathlib import Path


def render_terminal(
    title: str, metrics: dict[str, int], rows: list[dict[str, str]]
) -> str:
    """Format a report for a terminal."""
    lines = [title, *(f"{key}: {value}" for key, value in metrics.items())]
    lines.extend(
        " | ".join(f"{key}: {value}" for key, value in row.items()) for row in rows
    )
    return "\n".join(lines)


def render_json(
    title: str, metrics: dict[str, int], rows: list[dict[str, str]]
) -> str:
    """Serialize a report as JSON."""
    return json.dumps({"title": title, "metrics": metrics, "rows": rows}, indent=2)


def write_html_dashboard(
    title: str, metrics: dict[str, int], rows: list[dict[str, str]], out_path: Path
) -> None:
    """Write a self-contained dark-mode HTML dashboard."""
    escape = html.escape
    cards = "".join(
        f'<div class="card"><span>{escape(key)}</span><strong>{value:d}</strong></div>'
        for key, value in metrics.items()
    )
    columns = list(dict.fromkeys(key for row in rows for key in row))
    header = "".join(f"<th>{escape(key)}</th>" for key in columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(row.get(key, ''))}</td>" for key in columns) + "</tr>"
        for row in rows
    )
    document = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
* {{ box-sizing: border-box }}
body {{ background: #111827; color: #e5e7eb; font: 16px system-ui, sans-serif; margin: 2rem }}
.cards {{ display: flex; flex-wrap: wrap; gap: 1rem; margin: 1.5rem 0 }}
.card {{ background: #1f2937; border: 1px solid #374151; border-radius: 10px; padding: 1rem; min-width: 130px }}
.card span, .card strong {{ display: block }}
.card strong {{ font-size: 1.8rem; color: #93c5fd }}
.table {{ overflow-x: auto }}
table {{ width: 100%; border-collapse: collapse; background: #1f2937 }}
th, td {{ padding: .75rem; text-align: left; border-bottom: 1px solid #374151 }}
th {{ background: #273449 }}
</style></head><body><h1>{escape(title)}</h1>
<section class="cards">{cards}</section>
<div class="table"><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>
</body></html>"""
    out_path.write_text(document, encoding="utf-8")
