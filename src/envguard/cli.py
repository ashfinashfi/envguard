import argparse
from pathlib import Path
import sys
from envguard.analyzer import analyze_repo, fix_env_example
from envguard.reporter import format_json, format_terminal, write_html_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="envguard", description="Detect .env.example drift across a project.")
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("scan", "check"):
        p = sub.add_parser(name)
        p.add_argument("path", nargs="?", default=".", type=Path)
        p.add_argument("--json", action="store_true", dest="as_json")

    fix_p = sub.add_parser("fix")
    fix_p.add_argument("path", nargs="?", default=".", type=Path)
    fix_p.add_argument("--dry-run", action="store_true")

    rep_p = sub.add_parser("report")
    rep_p.add_argument("path", nargs="?", default=".", type=Path)
    rep_p.add_argument("--out", default=Path("report.html"), type=Path)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.path.resolve()

    if args.command in ("scan", "check"):
        report = analyze_repo(root)
        print(format_json(report) if args.as_json else format_terminal(report))
        if args.command == "check" and report.has_errors:
            return 1
        return 0

    if args.command == "fix":
        added = fix_env_example(root, dry_run=args.dry_run)
        if not added:
            print("No missing keys to add.")
        else:
            prefix = "Would add" if args.dry_run else "Added"
            print(f"{prefix}: {', '.join(added)}")
        return 0

    if args.command == "report":
        report = analyze_repo(root)
        write_html_report(report, args.out)
        print(f"Wrote HTML report to {args.out}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
