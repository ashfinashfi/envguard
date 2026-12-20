# EnvGuard

**EnvGuard** is a lightweight, zero-dependency Python CLI tool that keeps your project's `.env.example` template in sync with the environment variables actually referenced in your codebase, Dockerfiles, and CI workflows.

It helps teams catch missing or unused configuration keys early—locally in your terminal, in a browser-ready HTML dashboard, or automatically in GitHub Actions before code is merged.

---

## Why EnvGuard?

- **Prevent "works on my machine" failures:** Catch missing `.env.example` keys before teammates or deployments hit runtime errors.
- **Zero runtime dependencies:** Built purely with Python 3.11+ standard library modules (`ast`, `re`, `pathlib`, `argparse`, `json`, `html`).
- **Multi-format parsing:** Checks Python (`os.getenv`, `os.environ.get`, `os.environ[...]`), JS/TS (`process.env.*`, `import.meta.env.*`), `Dockerfile` (`ENV`, `ARG`), and YAML/GitHub Actions (`${{ env.* }}`, `${{ vars.* }}`, `environment:`).
- **CI-ready:** Exits with status code `1` on errors when running `envguard check`, making it an easy Pull Request gate.

---

## Installation

### Install directly from GitHub (for any project)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install git+https://github.com/ashfinashfi/envguard.git
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install git+https://github.com/ashfinashfi/envguard.git
```

### Local Development Install
```powershell
git clone https://github.com/ashfinashfi/envguard.git
cd envguard
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

---

## Quickstart & Commands

Run any command inside your project folder (replace `.` with a target path if needed):

### 1. Scan for drift (`scan`)
Prints a summary of references, template entries, errors, and warnings:
```powershell
envguard scan .
```
For machine-readable JSON output:
```powershell
envguard scan . --json
```

### 2. Gate CI / PR checks (`check`)
Works like `scan`, but exits with code `1` if any `error`-severity findings exist:
```powershell
envguard check .
```

### 3. Auto-update `.env.example` (`fix`)
Preview missing keys without modifying files:
```powershell
envguard fix . --dry-run
```
Append missing keys as blank `KEY=` entries under `# Added by envguard`:
```powershell
envguard fix .
```

### 4. Generate & View the HTML Report in Your Browser (`report`)
Generate a self-contained dark-mode HTML dashboard:
```powershell
envguard report . --out report.html
```

Then open `report.html` in your default web browser:
- **Windows (PowerShell):**
  ```powershell
  Start-Process report.html
  ```
- **macOS:**
  ```bash
  open report.html
  ```
- **Linux:**
  ```bash
  xdg-open report.html
  ```

*(You can also double-click `report.html` in File Explorer or drag it into any browser window. A sample generated report is included at `docs/index.html`.)*

---

## Example Output

```text
EnvGuard Report - C:\projects\sample_app
References: 5
Template Entries: 2
Errors: 4
Warnings: 3
Severity: ERROR | Code: MISSING_IN_EXAMPLE | Key: APP_PORT | Location: Dockerfile:2 | Message: Referenced in Dockerfile:2 but missing from .env.example
Severity: ERROR | Code: MISSING_IN_EXAMPLE | Key: DATABASE_URL | Location: app.py:3 | Message: Referenced in app.py:3 but missing from .env.example
Severity: WARNING | Code: UNUSED_IN_EXAMPLE | Key: UNUSED_LEGACY_KEY | Location: .env.example:2 | Message: Defined in .env.example but not referenced in code
```

---

## Using EnvGuard in GitHub Actions

Add `.github/workflows/envguard.yml` to any repository to check `.env.example` consistency on every push and pull request:

```yaml
name: EnvGuard Check

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  envguard:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install git+https://github.com/ashfinashfi/envguard.git
      - run: envguard check .
      - run: envguard report . --out envguard-report.html
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: envguard-report
          path: envguard-report.html
```

---

## Running Tests

```powershell
pip install pytest
pytest -v
```

---

## Project Documentation

- [`PLAN.md`](PLAN.md) — Problem analysis and architecture specification
- [`AGENTS.md`](AGENTS.md) — Coding standards and agent instructions
- [`CODEX_EVIDENCE.md`](CODEX_EVIDENCE.md) — 8-stage Build with Codex lifecycle evidence pack
