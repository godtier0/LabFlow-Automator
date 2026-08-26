# Changelog

All notable changes to LabFlow Automator are documented here.

## 1.2.0 - 2026-08-26

### Added

- Optional TOML configuration through `--config` for both `labflow` and
  `python app.py`.
- Strict validation for configuration sections, keys, value types, and
  thresholds. Configuration precedence is built-in defaults, then TOML values,
  then explicit command-line flags.
- Excel `.xlsx` input support through `openpyxl`, for individual files and
  mixed CSV/XLSX directories.

### Notes

- Cleaned output remains CSV for both CSV and XLSX inputs.
- This release is source-available under the PolyForm Noncommercial License
  1.0.0. Commercial or other profit-making use requires a separate commercial
  license; see [LICENSING.md](LICENSING.md).

## 1.1.0

- First source-available release under the PolyForm Noncommercial License
  1.0.0, with separate commercial licensing guidance in
  [LICENSING.md](LICENSING.md).

## 1.0.0

- Historical MIT-licensed snapshot. The existing `v1.0.0` tag and the rights
  granted under that snapshot's MIT License remain unchanged.
