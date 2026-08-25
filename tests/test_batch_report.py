import json

from src.batch_report import BatchReportGenerator


def test_generate_successful_batch_report(tmp_path):

    generator = BatchReportGenerator(tmp_path)

    file_results = [
        {
            "file": "plants.csv",
            "status": "SUCCESS",
            "rows_loaded": 7,
            "rows_exported": 7,
            "issues": 0,
            "output": "data/output/cleaned_plants.csv",
        }
    ]

    report = generator.generate(
        files_processed=1,
        files_succeeded=1,
        files_failed=0,
        rows_loaded=7,
        rows_exported=7,
        quality_issues=0,
        file_results=file_results,
    )

    assert "Files Processed : 1" in report
    assert "Files Succeeded : 1" in report
    assert "Files Failed    : 0" in report
    assert "Rows Loaded     : 7" in report
    assert "Rows Exported   : 7" in report
    assert "Quality Issues  : 0" in report

    assert "File   : plants.csv" in report
    assert "Status : SUCCESS" in report
    assert "Rows Loaded   : 7" in report
    assert "Rows Exported : 7" in report
    assert "Issues        : 0" in report
    assert "Output        : data/output/cleaned_plants.csv" in report

    assert "Batch processing completed successfully." in report


def test_generate_report_with_failed_file(tmp_path):

    generator = BatchReportGenerator(tmp_path)

    file_results = [
        {
            "file": "plants.csv",
            "status": "SUCCESS",
            "rows_loaded": 7,
            "rows_exported": 7,
            "issues": 0,
            "output": "data/output/cleaned_plants.csv",
        },
        {
            "file": "bad.csv",
            "status": "FAILED",
            "rows_loaded": 4,
            "rows_exported": 0,
            "issues": 0,
            "output": None,
            "error": "Could not parse CSV file: bad.csv",
        },
    ]

    report = generator.generate(
        files_processed=2,
        files_succeeded=1,
        files_failed=1,
        rows_loaded=11,
        rows_exported=7,
        quality_issues=0,
        file_results=file_results,
    )

    assert "Files Processed : 2" in report
    assert "Files Succeeded : 1" in report
    assert "Files Failed    : 1" in report

    assert "File   : bad.csv" in report
    assert "Status : FAILED" in report
    assert "Error         : Could not parse CSV file: bad.csv" in report

    assert "Batch processing completed with failures." in report


def test_generate_report_with_quality_issues(tmp_path):

    generator = BatchReportGenerator(tmp_path)

    file_results = [
        {
            "file": "plants.csv",
            "status": "SUCCESS",
            "rows_loaded": 7,
            "rows_exported": 7,
            "issues": 1,
            "output": "data/output/cleaned_plants.csv",
        }
    ]

    report = generator.generate(
        files_processed=1,
        files_succeeded=1,
        files_failed=0,
        rows_loaded=7,
        rows_exported=7,
        quality_issues=1,
        file_results=file_results,
    )

    assert "Quality Issues  : 1" in report
    assert "Issues        : 1" in report
    assert (
        "Batch processing completed "
        "with data quality issues."
    ) in report


def test_generate_report_shows_run_configuration(tmp_path):

    generator = BatchReportGenerator(tmp_path)

    report = generator.generate(
        files_processed=0,
        files_succeeded=0,
        files_failed=0,
        rows_loaded=0,
        rows_exported=0,
        quality_issues=0,
        file_results=[],
        dry_run=True,
        overwrite=True,
        fail_fast=True,
    )

    assert "Dry Run   : Enabled" in report
    assert "Overwrite : Enabled" in report
    assert "Fail Fast : Enabled" in report


def test_generate_empty_batch_report(tmp_path):

    generator = BatchReportGenerator(tmp_path)

    report = generator.generate(
        files_processed=0,
        files_succeeded=0,
        files_failed=0,
        rows_loaded=0,
        rows_exported=0,
        quality_issues=0,
        file_results=[],
    )

    assert "Files Processed : 0" in report
    assert "Files Succeeded : 0" in report
    assert "Files Failed    : 0" in report
    assert "Rows Loaded     : 0" in report
    assert "Rows Exported   : 0" in report

    assert "Batch processing completed successfully." in report


def test_save_report_creates_file(tmp_path):

    generator = BatchReportGenerator(tmp_path)

    report_text = "Test batch report"

    generator.save_report(report_text)

    report_files = list(
        tmp_path.glob("batch_report_*.txt")
    )

    assert len(report_files) == 1

    saved_report = report_files[0].read_text()

    assert saved_report == report_text


def test_generate_json_batch_report(tmp_path):

    generator = BatchReportGenerator(tmp_path)
    file_results = [
        {
            "file": "plants.csv",
            "status": "SUCCESS",
            "rows_loaded": 7,
            "rows_exported": 0,
            "issues": 1,
            "output": "data/output/cleaned_plants.csv",
        }
    ]

    report = generator.generate_json(
        files_processed=1,
        files_succeeded=1,
        files_failed=0,
        rows_loaded=7,
        rows_exported=0,
        quality_issues=1,
        file_results=file_results,
        dry_run=True,
        overwrite=True,
        fail_fast=True,
    )

    assert report["files"] == {
        "processed": 1,
        "succeeded": 1,
        "failed": 0,
    }
    assert report["rows"] == {"loaded": 7, "exported": 0}
    assert report["quality_issues"] == 1
    assert report["configuration"] == {
        "dry_run": True,
        "overwrite": True,
        "fail_fast": True,
    }
    assert report["file_results"] == file_results
    assert report["status"] == "completed_with_quality_issues"


def test_save_json_batch_report_creates_file(tmp_path):

    generator = BatchReportGenerator(tmp_path)
    report_data = {"files": {"processed": 2}}

    report_file = generator.save_json_report(report_data)

    assert report_file.name.startswith("batch_report_")
    assert report_file.suffix == ".json"
    assert json.loads(report_file.read_text(encoding="utf-8")) == report_data
