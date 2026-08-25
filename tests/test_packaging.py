from pathlib import Path
import tomllib


PROJECT_ROOT = Path(__file__).parents[1]


def test_package_exposes_existing_application_as_labflow_command():
    """The installed command should use the same entry point as app.py."""

    with (PROJECT_ROOT / "pyproject.toml").open("rb") as config_file:
        project = tomllib.load(config_file)["project"]

    assert project["scripts"]["labflow"] == "app:main"
    assert project["version"] == "1.0.0"
    assert project["dependencies"] == ["pandas"]
