import json
from pathlib import Path

from envguard.report_renderer import render_json, render_terminal, write_html_dashboard


def test_text_and_json() -> None:
    metrics = {"errors": 2}
    rows = [{"key": "A"}]
    assert render_terminal("Report", metrics, rows) == "Report\nerrors: 2\nkey: A"
    assert json.loads(render_json("Report", metrics, rows)) == {
        "title": "Report", "metrics": metrics, "rows": rows
    }


def test_html_escapes_content(tmp_path: Path) -> None:
    output = tmp_path / "report.html"
    write_html_dashboard("<title>", {"<count>": 1}, [{"<key>": "<script>"}], output)
    document = output.read_text(encoding="utf-8")
    for escaped in ("&lt;title&gt;", "&lt;count&gt;", "&lt;key&gt;", "&lt;script&gt;"):
        assert escaped in document
    assert "<script>" not in document
    assert "<table>" in document


def test_empty_report(tmp_path: Path) -> None:
    output = tmp_path / "empty.html"
    write_html_dashboard("Empty", {}, [], output)
    assert "Empty" in output.read_text(encoding="utf-8")
