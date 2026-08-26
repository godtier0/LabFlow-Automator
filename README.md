# LabFlow Automator

[![Tests](https://github.com/godtier0/LabFlow-Automator/actions/workflows/tests.yml/badge.svg)](https://github.com/godtier0/LabFlow-Automator/actions/workflows/tests.yml)
[![Latest release](https://img.shields.io/github/v/release/godtier0/LabFlow-Automator?label=release)](https://github.com/godtier0/LabFlow-Automator/releases/latest)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](https://github.com/godtier0/LabFlow-Automator/blob/main/pyproject.toml)
[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-blue)](https://github.com/godtier0/LabFlow-Automator/blob/main/LICENSE)

LabFlow Automator is a command-line Python tool for cleaning, validating, and reporting on CSV and Excel datasets. It processes either one supported file or every CSV and XLSX file in a directory, writes cleaned copies, and records per-file and batch-level processing results.

It is designed for repeatable data-quality workflows where a bad input file should be reported without stopping the rest of a batch.

## See it in action

```console
$ labflow data/incoming/plants.csv --overwrite
...
============================================================
RUN SUMMARY
============================================================
Files Processed : 1
Files Succeeded : 1
Files Failed    : 0

Rows Loaded     : 7
Rows Exported   : 7
Quality Issues  : 1
============================================================
```

The sample normalizes species names and detects the invalid numeric value
`twenty` as a data-quality issue without losing the rest of the dataset. See
the curated [cleaned CSV](examples/cleaned_plants.csv) and
[abbreviated JSON report](examples/plants_report.json).

## What it does

- Loads a CSV or XLSX file, or a directory containing both formats
- Validates datasets before cleaning, including empty datasets, duplicate or blank column names, and columns with more than 50% missing values
- Removes duplicate rows
- Trims whitespace from text values
- Normalizes text values, email addresses, and URLs
- Detects likely numeric and ISO-style date columns, then converts them when enabled
- Records missing values and numeric conversion problems as data-quality issues
- Exports cleaned files with a `cleaned_` filename prefix
- Generates timestamped TXT and JSON reports for each file and the batch
- Continues processing other files when one file fails
- Logs run activity to `logs/Labflow.log`

## Project structure

```text
LabFlow-Automator/
├── app.py                 # Application entry point
├── src/                   # Pipeline components
├── tests/                 # Automated pytest suite
├── data/
│   └── incoming/          # Sample input CSV/XLSX files
├── pyproject.toml         # Package metadata and labflow command
├── CONTRIBUTING.md        # Development and contribution guide
├── LICENSE                # PolyForm Noncommercial 1.0.0 terms
├── LICENSING.md           # Commercial licensing and license history
├── CHANGELOG.md           # Version history and release notes
├── requirements.txt
└── README.md
```

Generated cleaned data, reports, and logs are intentionally excluded from version control.

## Requirements and installation

LabFlow Automator requires Python 3.9 or newer. Create a virtual environment:

```console
git clone https://github.com/godtier0/LabFlow-Automator.git
cd LabFlow-Automator
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Or activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

Then install the project with its development and test dependencies:

```console
python -m pip install --editable ".[test]"
```

The editable install makes the `labflow` command available while keeping it connected to the local source code. To install only the application and its runtime dependencies, use `python -m pip install .` instead.

## Quick start

Process all CSV and XLSX files in the default input directory:

```powershell
labflow
```

By default, LabFlow reads files from `data/incoming/`, writes cleaned CSV files to `data/output/`, and saves reports in `reports/`.

To process one file:

```powershell
labflow data/incoming/plants.csv
```

To process a different directory:

```powershell
labflow path\to\data-folder
```

Show the installed version:

```powershell
labflow --version
```

Running `python app.py` remains supported and accepts the same arguments as the installed command.

## Command-line options

| Option | Purpose |
| --- | --- |
| `path` | Optional CSV/XLSX file or directory to process. Defaults to `data/incoming`. |
| `--output DIRECTORY` | Directory for cleaned CSV files. Defaults to `data/output`. |
| `--report-dir DIRECTORY` | Directory for timestamped reports. Defaults to `reports`. |
| `--config FILE` | Optional TOML configuration file. Built-in defaults apply when omitted. |
| `--dry-run` | Runs validation and cleaning without exporting cleaned CSV files. Reports are still generated. |
| `--overwrite` | Allows an existing cleaned output file to be replaced. |
| `--fail-fast` | Stops the run after the first file failure instead of continuing with the batch. |
| `--verbose` | Displays dataset details before and after cleaning. |
| `--quiet` | Suppresses detailed console output. |
| `--no-duplicates` | Disables duplicate-row removal. |
| `--no-whitespace` | Disables whitespace trimming. |
| `--no-text-cleaning` | Disables text, email, and URL normalization. |
| `--no-date-conversion` | Disables detected date conversion. |
| `--no-number-conversion` | Disables detected numeric conversion. |

Options can be combined. For example:

```powershell
labflow data/incoming --output cleaned_data --report-dir processing_reports --overwrite
```

Preview a run without creating cleaned CSV files:

```powershell
labflow data/incoming --dry-run
```

## Cleaning behavior

With the default settings, the cleaning pipeline removes duplicate rows, trims whitespace from text columns, and normalizes ordinary text to title case. Email values are trimmed and converted to lowercase; URLs are trimmed.

The type detector examines non-empty values to identify numeric, date/time, email, URL, and text columns. It preserves values with leading zeroes, such as IDs like `001`, as text rather than converting them to numbers.

For example, this input:

```csv
name,height
 Rose ,10
Fern,20
Rose,10
```

is cleaned to:

```csv
name,height
Rose,10
Fern,20
```

## Output and reports

Cleaned output is always CSV to preserve the existing export and downstream workflow. Both `plants.csv` and `plants.xlsx` produce:

```text
data/output/cleaned_plants.csv
```

Every processed file receives timestamped TXT and JSON reports containing row counts, transformations, missing-value counts, data-quality issues, and the active processing configuration. Each run also produces TXT and JSON batch reports summarizing successful and failed files, total rows, quality issues, per-file results, and run options such as dry-run, overwrite, and fail-fast.

If an output file already exists, LabFlow stops processing that file unless `--overwrite` is supplied. A failure is included in the batch report and does not prevent other files from being processed.

## Configuration

Default thresholds and cleaning settings are defined in [`src/config.py`](src/config.py), including:

- Numeric detection threshold: 60%
- Text/email/URL detection threshold: 80%
- Date detection threshold: 80%
- Maximum allowed missing values in a column: 50%

The command-line flags above let you disable individual cleaning steps for a run.

### TOML configuration

Pass an optional TOML file to either command form:

```bash
labflow data/incoming --config labflow.toml
python app.py data/incoming --config labflow.toml
```

```toml
[cleaning]
remove_duplicates = true
trim_whitespace = true
clean_text = true
convert_dates = true
convert_numbers = true

[detection]
numeric_threshold = 0.60
text_threshold = 0.80
date_threshold = 0.80

[validation]
max_missing_percentage = 0.50
```

All keys are optional. Built-in defaults apply first, TOML values override them,
and explicit `--no-*` command-line switches take final precedence. Section and
key names are strict; booleans must be TOML booleans, and thresholds must be
numbers from `0` through `1` inclusive. Invalid or missing configuration files
exit with status 2 before any CSV files are processed.

## Testing

The project uses `pytest` for automated tests across the pipeline, including loading, validation, detection, cleaning, exporting, reporting, batch reporting, utilities, and end-to-end processing.

```powershell
python -m pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, coding
expectations, and bug-report guidance.

## Technology

- Python
- pandas
- pytest
- argparse
- pathlib

## License

LabFlow Automator is **source-available**, not open-source software. The current
code is offered under the [PolyForm Noncommercial License 1.0.0](LICENSE), which
permits the noncommercial purposes described in that license.

Commercial or other profit-making use is not granted by the PolyForm
Noncommercial license and requires a separate commercial agreement from the
project owner. See [LICENSING.md](LICENSING.md) for contact instructions and the
license history, including the earlier MIT-licensed `v1.0.0` tagged snapshot.

## Release status

Version 1.2.0 adds optional, strictly validated TOML configuration and XLSX
input through `openpyxl`; cleaned output remains CSV. Read the
[v1.2.0 release](https://github.com/godtier0/LabFlow-Automator/releases/tag/v1.2.0)
or see [CHANGELOG.md](CHANGELOG.md) for the complete release summary.

The existing `v1.0.0` Git tag remains the historical MIT-licensed snapshot.
Versions from `v1.1.0` onward are source-available under PolyForm Noncommercial
1.0.0, with commercial use requiring a separate agreement as described in
[LICENSING.md](LICENSING.md). The package version is defined once in
`src/version.py` and shared by installed package metadata, `python app.py
--version`, and `labflow --version`.
