# LabFlow Automator

LabFlow Automator is a Python-based CSV data cleaning, validation, and reporting tool designed to automate common data-quality tasks.

It can process individual CSV files or entire directories, detect column data types, clean inconsistent values, validate data quality, export cleaned datasets, and generate processing reports.

## Features

* CSV file and batch-directory processing
* Automatic data-type detection
* Numeric conversion
* Date conversion
* Text cleaning
* Whitespace trimming
* Duplicate removal
* Missing-value validation
* Data-quality issue detection
* Dry-run mode
* Overwrite protection
* Configurable cleaning options
* Per-file processing reports
* Batch processing reports
* Logging
* Command-line interface
* Automated test suite

## Project Structure

```text
LabFlow-Automator/
│
├── app.py
│
├── src/
│   ├── arguments.py
│   ├── batch_report.py
│   ├── cleaner.py
│   ├── config.py
│   ├── detector.py
│   ├── exporter.py
│   ├── inspector.py
│   ├── loader.py
│   ├── logger.py
│   ├── report.py
│   ├── utils.py
│   └── validator.py
│
├── tests/
│   ├── test_batch_report.py
│   ├── test_cleaner.py
│   ├── test_detector.py
│   ├── test_exporter.py
│   ├── test_loader.py
│   ├── test_pipeline.py
│   ├── test_report.py
│   ├── test_utils.py
│   └── test_validator.py
│
├── data/
│   ├── incoming/
│   └── output/
│
└── reports/
```

## Installation

Clone the repository and move into the project directory:

```bash
git clone <your-repository-url>
cd LabFlow-Automator
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Basic Usage

Process all CSV files in the default input directory:

```powershell
python app.py
```

The default input directory is:

```text
data/incoming/
```

Cleaned files are exported to:

```text
data/output/
```

Reports are saved to:

```text
reports/
```

## Process a Specific CSV File

```powershell
python app.py data/incoming/plants.csv
```

## Process a Directory

```powershell
python app.py data/incoming/
```

## Dry Run

Preview processing without creating cleaned CSV files:

```powershell
python app.py --dry-run
```

## Overwrite Existing Files

By default, existing output files are protected.

To allow overwriting:

```powershell
python app.py --overwrite
```

## Cleaning Options

### Disable duplicate removal

```powershell
python app.py --no-duplicates
```

### Disable whitespace trimming

```powershell
python app.py --no-whitespace
```

### Disable text cleaning

```powershell
python app.py --no-text-cleaning
```

### Disable date conversion

```powershell
python app.py --no-date-conversion
```

### Disable numeric conversion

```powershell
python app.py --no-number-conversion
```

These options can also be combined:

```powershell
python app.py --no-duplicates --no-whitespace --no-text-cleaning
```

## Output Directory

A custom output directory can be specified:

```powershell
python app.py --output cleaned_data
```

## Report Directory

A custom report directory can be specified:

```powershell
python app.py --report-dir processing_reports
```

## Verbose Mode

Verbose mode displays additional information about the dataset during processing:

```powershell
python app.py --verbose
```

## Quiet Mode

Quiet mode suppresses detailed terminal output while still processing the files:

```powershell
python app.py --quiet
```

## Data Validation

LabFlow Automator validates datasets before cleaning.

Examples of validation failures include:

* Empty CSV files
* Columns containing excessive missing values
* Invalid data conditions

A failed file does not stop the entire batch. The application records the failure and continues processing the remaining files.

## Data-Type Detection

The application automatically attempts to identify common column types, including:

* Numeric
* Text
* Email
* URL
* Date/time
* Empty columns

Detection uses configurable thresholds defined in `src/config.py`.

## Data Cleaning

Depending on the configuration, LabFlow Automator can:

1. Remove duplicate records
2. Trim unnecessary whitespace
3. Clean text values
4. Convert date-like values
5. Convert numeric values

Cleaning statistics are tracked during processing and included in the generated reports.

## Reporting

The application generates two levels of reports.

### Individual File Reports

Each successfully processed file receives a report containing information such as:

* Rows loaded
* Rows exported
* Duplicates removed
* Whitespace changes
* Text columns cleaned
* Date conversions
* Numeric conversions
* Missing values
* Data-quality issues
* Processing configuration

### Batch Report

When processing multiple files, LabFlow generates a batch report containing:

* Number of files processed
* Successful files
* Failed files
* Total rows loaded
* Total rows exported
* Total quality issues
* Per-file processing results

## Testing

The project uses `pytest`.

Run the complete test suite with:

```powershell
pytest
```

The test suite covers:

* Batch reporting
* Cleaning
* Data-type detection
* Exporting
* Loading
* End-to-end pipeline processing
* Individual reports
* Utility functions
* Validation

## Example

Suppose the input contains:

```text
name,height
 Rose ,10
Fern,20
Oak,30
```

After cleaning, the resulting data can become:

```text
name,height
Rose,10
Fern,20
Oak,30
```

The application also records what transformations occurred in the processing report.

## Error Handling

LabFlow Automator processes files independently.

If one file fails validation or processing, the application records the error and continues with the remaining files.

For example:

```text
Files Processed : 6
Files Succeeded : 4
Files Failed    : 2
```

This makes the application suitable for batch-processing workflows where one problematic dataset should not prevent other datasets from being processed.

## Configuration

Default application settings are stored in:

```text
src/config.py
```

Examples include:

```python
NUMERIC_THRESHOLD = 0.60
TEXT_THRESHOLD = 0.80
DATE_THRESHOLD = 0.80
MAX_MISSING_PERCENTAGE = 0.50
```

Cleaning behavior can also be modified through the command-line interface.

## Technologies

* Python
* pandas
* pytest
* argparse
* pathlib

## Current Test Status

The project currently has a comprehensive automated test suite covering the core processing pipeline and supporting components.

Run:

```powershell
pytest
```

to verify the current state of the project.

## License

Add your preferred license before publishing the project publicly.
