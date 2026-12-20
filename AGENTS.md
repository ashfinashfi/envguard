# AGENTS.md — EnvGuard

## Project Goal
EnvGuard is a zero-dependency Python CLI tool that detects environment variable drift between source code, Docker/CI configs, and `.env` / `.env.example` files.

## Rules
- Python 3.11+ standard library ONLY in `src/envguard/` (no third-party runtime packages).
- Testing uses `pytest` only.
- Keep modules small, typed, and single-purpose.
- Cross-platform paths: always use `pathlib.Path` (must work on Windows PowerShell and Linux CI).
- Never modify files outside the requested task.

## Commands
- Run all tests: `pytest -q`
- Run CLI locally: `python -m envguard.cli --help`

## Definition of Done
- All unit tests pass (`pytest -q`).
- Type hints on all public functions.
- Edge cases handled cleanly without unhandled exceptions.