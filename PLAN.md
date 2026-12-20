## 1. Problem Analysis

The sample repository contains three files. The `.github/workflows/` directory contains no files. Compare keys by exact, case-sensitive name.

| Key | Reference | `.env.example` | Finding |
| --- | --- | --- | --- |
| `STRIPE_API_KEY` | `app.py:2`, `os.getenv` | Non-empty sample value | Present; blank the template value. |
| `DATABASE_URL` | `app.py:3`, `os.environ[...]` | Missing | Add a blank template entry. Direct access requires the key at runtime. |
| `DEBUG_MODE` | `app.py:4`, `os.getenv` | Missing | Add a blank template entry. Code defaults to `false` when absent. |
| `APP_PORT` | `Dockerfile:2`, `ENV` | Missing | Docker-only declaration absent from the example. Docker sets it to `8000`; no Python reference was found. |
| `MISSING_FROM_EXAMPLE` | `Dockerfile:3`, `ENV` | Missing | Docker-only declaration absent from the example. Docker sets it to `1`; no Python reference was found. |
| `UNUSED_LEGACY_KEY` | No code or Dockerfile reference | Non-empty sample value | Unused in the inspected files; review for removal and blank the value if retained. |

### Summary

- Missing from `.env.example`: `DATABASE_URL`, `DEBUG_MODE`, `APP_PORT`, `MISSING_FROM_EXAMPLE`.
- Unused example key: `UNUSED_LEGACY_KEY`.
- Non-empty example values: `STRIPE_API_KEY`, `UNUSED_LEGACY_KEY`. Use empty values in the template; the Stripe sample resembles a placeholder and should not be treated as a verified credential.
- Dockerfile mismatches: both `ENV` keys are absent from the example. Neither is referenced by `app.py`. Docker defaults may be intentional, so confirm whether they should be documented in the example.

This is a static comparison of the fixture. No code or fixture files were changed.

## 2. Architecture & CLI Spec

### Data models

`src/envguard/models.py` defines standard-library dataclasses:

- `EnvRef` records a key, source path, one-based line number and source kind.
- `EnvEntry` records a key, template value, path and line number.
- `Finding` records a code, severity, key, message and optional location.
- `ScanReport` groups references, entries and findings for a repository path and exposes `has_errors`.

Paths use `pathlib.Path`. Severity is `error` or `warning`.

### Commands

- `envguard scan <path>` scans the repository and prints findings.
- `envguard check <path>` exits 1 if errors exist, otherwise 0.
- `envguard fix <path>` appends missing keys with empty values to `.env.example`, preserving existing entries.
- `envguard report <path> --out report.html` writes a static HTML report to the specified path.

This step defines the data models. Scanning and CLI execution remain planned.
