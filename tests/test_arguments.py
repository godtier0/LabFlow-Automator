import pytest

from src.arguments import CLIArguments


def test_version(capsys, monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["labflow", "--version"]
    )

    with pytest.raises(SystemExit) as exc_info:
        CLIArguments().parse()

    assert exc_info.value.code == 0

    captured = capsys.readouterr()

    assert captured.out.strip() == "LabFlow Automator 1.0.0"