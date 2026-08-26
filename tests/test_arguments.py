import pytest

from src.arguments import CLIArguments
from src.version import __version__


def test_version(capsys, monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["labflow", "--version"]
    )

    with pytest.raises(SystemExit) as exc_info:
        CLIArguments().parse()

    assert exc_info.value.code == 0

    captured = capsys.readouterr()

    assert captured.out.strip() == f"LabFlow Automator {__version__}"


def test_fail_fast_option(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["labflow", "--fail-fast"]
    )

    args = CLIArguments().parse()

    assert args.fail_fast is True


def test_config_option_loads_valid_toml(tmp_path, monkeypatch):
    config_file = tmp_path / "labflow.toml"
    config_file.write_text("[cleaning]\nclean_text = false\n")
    monkeypatch.setattr(
        "sys.argv", ["labflow", "--config", str(config_file)]
    )

    args = CLIArguments().parse()

    assert args.config == str(config_file)
    assert args.config_values == {"CLEAN_TEXT": False}


def test_invalid_config_exits_with_status_two(tmp_path, monkeypatch):
    missing = tmp_path / "missing.toml"
    monkeypatch.setattr("sys.argv", ["labflow", "--config", str(missing)])

    with pytest.raises(SystemExit) as exc_info:
        CLIArguments().parse()

    assert exc_info.value.code == 2
