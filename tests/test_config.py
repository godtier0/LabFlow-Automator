import pytest

from src.config import ConfigurationError, load_config


def write_config(tmp_path, content):
    path = tmp_path / "labflow.toml"
    path.write_text(content)
    return path


def test_load_config_supports_cleaning_and_thresholds(tmp_path):
    path = write_config(
        tmp_path,
        """
[cleaning]
remove_duplicates = false
trim_whitespace = false
clean_text = false
convert_dates = false
convert_numbers = false

[detection]
numeric_threshold = 0.7
text_threshold = 0.9
date_threshold = 1

[validation]
max_missing_percentage = 0.25
""",
    )

    assert load_config(path) == {
        "REMOVE_DUPLICATES": False,
        "TRIM_WHITESPACE": False,
        "CLEAN_TEXT": False,
        "CONVERT_DATES": False,
        "CONVERT_NUMBERS": False,
        "NUMERIC_THRESHOLD": 0.7,
        "TEXT_THRESHOLD": 0.9,
        "DATE_THRESHOLD": 1.0,
        "MAX_MISSING_PERCENTAGE": 0.25,
    }


@pytest.mark.parametrize(
    "content, message",
    [
        ("[other]\nvalue = true\n", "unknown configuration section"),
        ("[cleaning]\nother = true\n", "unknown key"),
        ("[cleaning]\nclean_text = 'yes'\n", "must be a boolean"),
        ("[detection]\nnumeric_threshold = 1.1\n", "between 0 and 1"),
        ("[validation]\nmax_missing_percentage = -0.1\n", "between 0 and 1"),
        ("[detection]\ntext_threshold = true\n", "between 0 and 1"),
    ],
)
def test_load_config_rejects_invalid_values(tmp_path, content, message):
    with pytest.raises(ConfigurationError, match=message):
        load_config(write_config(tmp_path, content))


def test_load_config_rejects_missing_file(tmp_path):
    with pytest.raises(ConfigurationError, match="not found"):
        load_config(tmp_path / "missing.toml")


def test_load_config_rejects_malformed_toml(tmp_path):
    with pytest.raises(ConfigurationError, match="unable to read"):
        load_config(write_config(tmp_path, "[cleaning\nclean_text = true"))
