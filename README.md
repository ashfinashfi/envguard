# EnvGuard

**Stop broken deployments and "works on my machine" surprises caused by `.env.example` drift.**

EnvGuard is a zero-dependency Python CLI tool that scans your codebase and configuration files for environment variable references, compares them against your `.env.example` template, flags discrepancies, auto-fixes missing keys, and generates a self-contained dark-mode HTML report.

---

## Why EnvGuard?

Developers frequently add a new environment variable in code (e.g., `DATABASE_URL` or `STRIPE_API_KEY`), test it locally, and forget to add it to `.env.example`. When a teammate pulls the repo—or when the app deploys—it crashes because the required variable was never documented.

EnvGuard acts as an automated **pre-flight checklist**:
- **Locally:** Run `envguard fix .` before committing to keep `.env.example` in sync.
- **In CI/CD:** Run `envguard check .` in GitHub Actions to block Pull Requests that introduce undocumented environment variables.
- **For Teams:** Generate a shareable dark-mode HTML dashboard (`envguard report`) with zero external dependencies.

---

## What It Checks

| Finding Code | Severity | Meaning |
| :--- | :--- | :--- |
| `MISSING_IN_EXAMPLE` | `error` | Referenced in source code, `Dockerfile`, or YAML, but missing from `.env.example`. |
| `UNUSED_IN_EXAMPLE` | `warning` | Defined in `.env.example`, but no longer referenced anywhere in the project. |
| `NON_EMPTY_TEMPLATE_VALUE` | `warning` | A template entry in `.env.example` has a non-empty value instead of a blank placeholder (`KEY=`). |

---

## Supported Files

- **Python (`.py`):** `os.getenv(...)`, `os.environ.get(...)`, `os.environ["..."]` (uses Python `ast` with regex fallback)
- **JavaScript / TypeScript (`.js`, `.ts`, `.jsx`, `.tsx`):** `process.env.VAR`, `process.env["VAR"]`, `import.meta.env.VAR`
- **Docker (`Dockerfile`, `Dockerfile.*`):** `ENV KEY=...`, `ARG KEY`
- **YAML (`.yml`, `.yaml`):** GitHub Actions `${{ env.X }}`, `${{ vars.X }}`, and `environment:` keys
- **Templates (`.env.example`):** Blank lines, `#` comments, inline comments, `export KEY=VAL`, single/double quotes, CRLF (`\r\n`), and `=` inside values

*(Automatically skips `.git`, `.venv`, `node_modules`, and `__pycache__`.)*

---

## Installation

Requires **Python 3.11+** (zero third-party runtime dependencies).

### Install Directly from GitHub (Any Project)
**Windows PowerShell:**
```powershell
python -m pip install "git+https://github.com/ashfinashfi/envguard.git"
```

**Linux / macOS:**
```bash
python3 -m pip install "git+https://github.com/ashfinashfi/envguard.git"
```

### Local Development Install
```powershell
git clone https://github.com/ashfinashfi/envguard.git
cd envguard
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate
python -m pip install -e .
```

---

## Quickstart & CLI Reference

All commands default to the current directory (`.`) if `<path>` is omitted.

| Command | Description |
| :--- | :--- |
| `envguard scan <path>` | Scan project and print findings (`--json` for JSON output). Always exits `0`. |
| `envguard check <path>` | Same as `scan`, but exits with code `1` if any `error` findings exist (ideal for CI). |
| `envguard fix <path>` | Appends missing keys as `KEY=` under `# Added by envguard` in `.env.example` (`--dry-run` to preview). |
| `envguard report <path> --out report.html` | Generates a self-contained dark-mode HTML report (defaults to `report.html`). |
| `Start-Process report.html` | Open the generated visual report in your browser). |
### Example Output
```text
$ envguard scan tests/fixtures/sample_repo
EnvGuard Report - C:\Users\ashfi\Downloads\envguard\tests\fixtures\sample_repo
References: 5
Template Entries: 2
Errors: 4
Warnings: 3
Severity: ERROR | Code: MISSING_IN_EXAMPLE | Key: APP_PORT | Location: ...\Dockerfile:2 | Message: Referenced in Dockerfile:2 but missing from .env.example
Severity: ERROR | Code: MISSING_IN_EXAMPLE | Key: DATABASE_URL | Location: ...\app.py:3 | Message: Referenced in app.py:3 but missing from .env.example
...
```

```text
$ envguard fix . --dry-run
Would add: APP_PORT, DATABASE_URL, DEBUG_MODE, MISSING_FROM_EXAMPLE
```

---

## Using EnvGuard in GitHub Actions (For Your Team's Repo)

Add `.github/workflows/envguard.yml` to any repository to block PRs with missing `.env.example` keys:

```yaml
name: EnvGuard Check

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: python -m pip install "git+https://github.com/ashfinashfi/envguard.git"
      - run: envguard check .
```

---

## Project Architecture

```text
src/envguard/
├── models.py            # Dataclasses: EnvRef, EnvEntry, Finding, ScanReport
├── env_parser.py        # .env / .env.example parser
├── parsers.py           # Pure single-file AST & regex parsers (Python, JS/TS, Docker, YAML)
├── scanner.py           # Directory walker dispatching parsers by file type
├── diff_engine.py       # Pure key-set comparison logic
├── analyzer.py          # Drift analysis & safe .env.example updater
├── report_renderer.py   # Self-contained terminal, JSON, and dark-mode HTML renderer
├── reporter.py          # ScanReport-to-renderer adapter
└── cli.py               # argparse CLI entry point (`scan`, `check`, `fix`, `report`)
```

---

## Running Tests

```powershell
python -m pip install pytest
pytest -v
```

---

## Build with Codex

Built for the **GeeksforGeeks × OpenAI Build with Codex** challenge. See [AGENTS.md](AGENTS.md), [PLAN.md](PLAN.md), and [CODEX_EVIDENCE.md](CODEX_EVIDENCE.md) for the full 8-stage lifecycle log and model discipline notes.
