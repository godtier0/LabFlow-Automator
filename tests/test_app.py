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


def test_main_quiet_mode_suppresses_missing_input_message(
    tmp_path, monkeypatch, capsys
):
    """Quiet mode should not print a missing-input message to the terminal."""

    missing_file = tmp_path / "does_not_exist.csv"

    monkeypatch.setattr(
        "sys.argv",
        ["labflow", str(missing_file), "--quiet"],
    )

    main()

    captured = capsys.readouterr()

    assert captured.out == ""
