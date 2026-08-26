from app import main
from src.config import config


def test_main_applies_cleaning_options(tmp_path, monkeypatch):
    """Command-line switches should update the application's cleaning config."""

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--no-duplicates",
            "--no-whitespace",
            "--no-text-cleaning",
            "--no-date-conversion",
            "--no-number-conversion",
            "--quiet",
        ],
    )
    monkeypatch.setattr(config, "REMOVE_DUPLICATES", True)
    monkeypatch.setattr(config, "TRIM_WHITESPACE", True)
    monkeypatch.setattr(config, "CLEAN_TEXT", True)
    monkeypatch.setattr(config, "CONVERT_DATES", True)
    monkeypatch.setattr(config, "CONVERT_NUMBERS", True)
    monkeypatch.setattr(config, "QUIET", False)

    main()

    assert config.REMOVE_DUPLICATES is False
    assert config.TRIM_WHITESPACE is False
    assert config.CLEAN_TEXT is False
    assert config.CONVERT_DATES is False
    assert config.CONVERT_NUMBERS is False
    assert config.QUIET is True


def test_main_applies_toml_then_cli_no_flags(tmp_path, monkeypatch):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    config_file = tmp_path / "labflow.toml"
    config_file.write_text(
        """
[cleaning]
remove_duplicates = true
trim_whitespace = false

[detection]
numeric_threshold = 0.75

[validation]
max_missing_percentage = 0.25
"""
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--config",
            str(config_file),
            "--no-duplicates",
            "--quiet",
        ],
    )

    main()

    assert config.REMOVE_DUPLICATES is False
    assert config.TRIM_WHITESPACE is False
    assert config.CLEAN_TEXT is True
    assert config.NUMERIC_THRESHOLD == 0.75
    assert config.MAX_MISSING_PERCENTAGE == 0.25


def test_main_quiet_mode_suppresses_missing_input_message(
    tmp_path, monkeypatch, capsys
):
    """Quiet mode should not print a missing-input message to the terminal."""

    missing_file = tmp_path / "does_not_exist.csv"

    monkeypatch.setattr(
        "sys.argv",
        ["labflow", str(missing_file), "--quiet"],
    )

    exit_code = main()

    captured = capsys.readouterr()

    assert captured.out == ""
    assert exit_code == 1


def test_main_returns_zero_after_successful_processing(
    tmp_path, monkeypatch
):
    """A successful run should return a zero exit status."""

    input_file = tmp_path / "plants.csv"
    input_file.write_text("name,height\nRose,10\n")

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_file),
            "--output",
            str(tmp_path / "output"),
            "--report-dir",
            str(tmp_path / "reports"),
            "--quiet",
        ],
    )

    assert main() == 0


def test_main_creates_text_and_json_reports(tmp_path, monkeypatch):
    """A successful run should create both report formats."""

    input_file = tmp_path / "plants.csv"
    input_file.write_text("name,height\nRose,10\n")
    report_dir = tmp_path / "reports"

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_file),
            "--output",
            str(tmp_path / "output"),
            "--report-dir",
            str(report_dir),
            "--dry-run",
            "--quiet",
        ],
    )

    assert main() == 0
    assert len(list(report_dir.glob("plants_report_*.txt"))) == 1
    assert len(list(report_dir.glob("plants_report_*.json"))) == 1
    assert len(list(report_dir.glob("batch_report_*.txt"))) == 1
    assert len(list(report_dir.glob("batch_report_*.json"))) == 1


def test_main_fail_fast_stops_after_first_failure(
    tmp_path, monkeypatch
):
    """Fail-fast mode should leave later files unprocessed."""

    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "a_bad.csv").write_text("name,height\n")
    (input_dir / "b_good.csv").write_text("name,height\nFern,20\n")

    output_dir = tmp_path / "output"

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--output",
            str(output_dir),
            "--report-dir",
            str(tmp_path / "reports"),
            "--fail-fast",
            "--quiet",
        ],
    )

    assert main() == 1
    assert not (output_dir / "cleaned_b_good.csv").exists()
