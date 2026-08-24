from pathlib import Path

from src.report import ReportGenerator
from src.config import config


def get_statistics():
    return {
        "duplicates_removed": 1,
        "whitespace_trimmed": 2,
        "text_columns_cleaned": 3,
        "date_columns_converted": 1,
        "numeric_columns_converted": 2,
    }


def test_generate_report_contains_basic_information(tmp_path):

    generator = ReportGenerator(tmp_path)

    report = generator.generate(
        rows_before=10,
        rows_after=9,
        missing_values=1,
        filename="cleaned_plants.csv",
        input_filename="plants.csv",
        statistics=get_statistics(),
        issues=[],
        config=config,
    )

    assert "Rows Loaded     : 10" in report
    assert "Rows Exported   : 9" in report
    assert "Missing Values            : 1" in report
    assert "Duplicates Removed        : 1" in report
    assert "Numeric Columns Converted : 2" in report


def test_generate_report_without_issues_reports_success(tmp_path):

    generator = ReportGenerator(tmp_path)

    report = generator.generate(
        rows_before=10,
        rows_after=10,
        missing_values=0,
        filename="cleaned_plants.csv",
        input_filename="plants.csv",
        statistics=get_statistics(),
        issues=[],
        config=config,
    )

    assert "No data quality issues detected." in report
    assert "Processing completed successfully." in report
    assert "Data Quality Issues      : 0" in report
    assert "Rows With Issues         : 0" in report
    assert "Clean Rows               : 10" in report
    assert "Data Quality Score       : 100.0%" in report


def test_generate_report_with_issues_calculates_quality_score(tmp_path):

    generator = ReportGenerator(tmp_path)

    issues = [
        {
            "column": "height",
            "row": 2,
            "value": "Twenty",
            "issue": "Could not convert value to numeric",
        },
        {
            "column": "height",
            "row": 4,
            "value": None,
            "issue": "Missing value",
        },
    ]

    report = generator.generate(
        rows_before=10,
        rows_after=10,
        missing_values=1,
        filename="cleaned_plants.csv",
        input_filename="plants.csv",
        statistics=get_statistics(),
        issues=issues,
        config=config,
    )

    assert "Data Quality Issues      : 2" in report
    assert "Rows With Issues         : 2" in report
    assert "Clean Rows               : 8" in report
    assert "Data Quality Score       : 80.0%" in report

    assert "Column : height" in report
    assert "Row    : 2" in report
    assert "Value  : Twenty" in report
    assert "Could not convert value to numeric" in report

    assert "Processing completed with data quality issues." in report


def test_generate_report_counts_unique_affected_rows(tmp_path):

    generator = ReportGenerator(tmp_path)

    issues = [
        {
            "column": "name",
            "row": 2,
            "value": None,
            "issue": "Missing value",
        },
        {
            "column": "height",
            "row": 2,
            "value": "Twenty",
            "issue": "Could not convert value to numeric",
        },
        {
            "column": "date",
            "row": 4,
            "value": "bad-date",
            "issue": "Invalid date",
        },
    ]

    report = generator.generate(
        rows_before=10,
        rows_after=10,
        missing_values=2,
        filename="cleaned.csv",
        input_filename="plants.csv",
        statistics=get_statistics(),
        issues=issues,
        config=config,
    )

    # Three issues, but only two rows are affected.
    assert "Data Quality Issues      : 3" in report
    assert "Rows With Issues         : 2" in report
    assert "Clean Rows               : 8" in report
    assert "Data Quality Score       : 80.0%" in report


def test_generate_report_shows_configuration(tmp_path):

    generator = ReportGenerator(tmp_path)

    original_values = (
        config.REMOVE_DUPLICATES,
        config.TRIM_WHITESPACE,
        config.CLEAN_TEXT,
        config.CONVERT_DATES,
        config.CONVERT_NUMBERS,
        config.QUIET,
    )

    try:

        config.REMOVE_DUPLICATES = False
        config.TRIM_WHITESPACE = True
        config.CLEAN_TEXT = False
        config.CONVERT_DATES = True
        config.CONVERT_NUMBERS = False
        config.QUIET = True

        report = generator.generate(
            rows_before=5,
            rows_after=5,
            missing_values=0,
            filename="cleaned.csv",
            input_filename="plants.csv",
            statistics=get_statistics(),
            issues=[],
            config=config,
            dry_run=True,
            overwrite=True,
        )

        assert "Remove Duplicates       : Disabled" in report
        assert "Trim Whitespace         : Enabled" in report
        assert "Clean Text              : Disabled" in report
        assert "Convert Dates           : Enabled" in report
        assert "Convert Numbers         : Disabled" in report
        assert "Dry Run                 : Enabled" in report
        assert "Overwrite               : Enabled" in report

    finally:

        (
            config.REMOVE_DUPLICATES,
            config.TRIM_WHITESPACE,
            config.CLEAN_TEXT,
            config.CONVERT_DATES,
            config.CONVERT_NUMBERS,
            config.QUIET,
        ) = original_values


def test_save_report_creates_timestamped_file(tmp_path):

    generator = ReportGenerator(tmp_path)

    report_text = "Test processing report"

    saved_path = generator.save_report(
        report_text,
        "plants.csv"
    )

    report_files = list(tmp_path.glob("plants_report_*.txt"))

    assert len(report_files) == 1

    saved_report = report_files[0].read_text()

    assert saved_report == report_text
    assert saved_path == report_files[0]


def test_save_report_uses_utf8_and_unique_filenames(tmp_path):

    generator = ReportGenerator(tmp_path)

    first_report = generator.save_report(
        "Temperature: 24°C",
        "plants.csv"
    )

    second_report = generator.save_report(
        "Temperature: 25°C",
        "plants.csv"
    )

    assert first_report != second_report
    assert first_report.read_text(encoding="utf-8") == "Temperature: 24°C"
    assert second_report.read_text(encoding="utf-8") == "Temperature: 25°C"


def test_zero_rows_report(tmp_path):

    generator = ReportGenerator(tmp_path)

    report = generator.generate(
        rows_before=0,
        rows_after=0,
        missing_values=0,
        filename="cleaned.csv",
        input_filename="empty.csv",
        statistics=get_statistics(),
        issues=[],
        config=config,
    )

    assert "No data was processed." in report
    assert "Data Quality Score       : 0.0%" in report
