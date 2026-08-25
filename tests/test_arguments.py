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
