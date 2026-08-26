# Contributing to LabFlow Automator

Thank you for taking the time to improve LabFlow Automator. Small, focused
changes with clear tests and documentation are easiest to review.

## Set up a development environment

LabFlow Automator supports Python 3.9 and newer. Fork or clone the repository,
then create a virtual environment from the repository root:

```console
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Or activate it on Linux or macOS:

```bash
source .venv/bin/activate
```

Install the package and test dependencies in editable mode:

```console
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

Run the full test suite before submitting a change:

```console
python -m pytest
```

## Project structure

- `app.py` contains the application entry point.
- `src/` contains configuration, loading, cleaning, validation, exporting, and
  reporting components.
- `tests/` contains the pytest suite.
- `data/incoming/` contains small sample datasets.
- `pyproject.toml` defines packaging, dependencies, and the `labflow` command.

## Coding expectations

- Keep changes focused and preserve existing command-line behavior unless the
  change intentionally updates it.
- Follow the style of the surrounding Python code and prefer clear names and
  small functions.
- Add or update tests for behavior changes and bug fixes.
- Update user-facing documentation when commands, configuration, or output
  change.
- Do not commit generated output, reports, logs, virtual environments, or
  secrets.

## Reporting bugs

Open a GitHub issue with a short description, reproduction steps, expected and
actual behavior, Python and operating-system versions, and a minimal sanitized
input file when relevant. Include the command used and the complete traceback
or error message. Remove private, personal, or commercially sensitive data
before attaching logs or datasets.

## Licensing

LabFlow Automator is **source-available, not OSI open source**. Contributions to
current versions are made under the project's
[PolyForm Noncommercial License 1.0.0](LICENSE). Review [LICENSING.md](LICENSING.md)
for commercial-use terms and the license history before contributing.
