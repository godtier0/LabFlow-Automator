from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - exercised on Python < 3.11
    import tomli as tomllib

from src.version import __version__


PROJECT_ROOT = Path(__file__).parents[1]


def test_package_exposes_existing_application_as_labflow_command():
    """The installed command should use the same entry point as app.py."""

    with (PROJECT_ROOT / "pyproject.toml").open("rb") as config_file:
        config = tomllib.load(config_file)
        project = config["project"]

    assert project["scripts"]["labflow"] == "app:main"
    assert project["dynamic"] == ["version"]
    assert config["tool"]["setuptools"]["dynamic"]["version"] == {
        "attr": "src.version.__version__"
    }
    assert __version__ == "1.2.0"
    assert project["dependencies"] == [
        "pandas",
        "openpyxl",
        "tomli>=1.1.0; python_version < '3.11'",
    ]
