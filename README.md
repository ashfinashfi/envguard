# EnvGuard

EnvGuard is a lightweight Python CLI that helps keep `.env.example` templates in sync with environment variable references in code and configuration. It requires Python 3.11 or newer and has no runtime dependencies.

## Installation

From a local checkout, install in editable mode.

Windows PowerShell

```powershell
python -m pip install -e .
```

Linux/macOS

```bash
python3 -m pip install -e .
```

To install from GitHub, replace `<your-username>` with the repository owner.

```powershell
python -m pip install "git+https://github.com/<your-username>/envguard.git"
```

```bash
python3 -m pip install "git+https://github.com/<your-username>/envguard.git"
```

## Usage

The path defaults to the current directory.

| Command | Purpose |
| --- | --- |
| `envguard scan <path>` | Display findings. Add `--json` for JSON output. |
| `envguard check <path>` | Display findings and exit with status 1 when errors exist. Supports `--json`. |
| `envguard fix <path>` | Append missing keys to `.env.example`. Use `--dry-run` to preview. |
| `envguard report <path> --out report.html` | Write an HTML report. The default output is `report.html`. |

Example fix output

```text
$ envguard fix . --dry-run
Would add: DATABASE_URL
```

## GitHub Actions

Run a check on pushes and pull requests with a workflow in `.github/workflows/envguard.yml`.

```yaml
name: EnvGuard
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: python -m pip install -e .
      - run: envguard check .
```
