from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python 3.9/3.10 only
    import tomli as tomllib


class ConfigurationError(ValueError):
    """Raised when a TOML configuration file is invalid."""


class config:

    # Detection thresholds
    NUMERIC_THRESHOLD = 0.60
    TEXT_THRESHOLD = 0.80
    DATE_THRESHOLD = 0.80

    # Validation
    MAX_MISSING_PERCENTAGE = 0.50

    # Export
    EXPORT_INDEX = False

    # Cleaning options
    REMOVE_DUPLICATES = True
    TRIM_WHITESPACE = True
    CLEAN_TEXT = True
    CONVERT_DATES = True
    CONVERT_NUMBERS = True
    QUIET = False


DEFAULTS = {
    "REMOVE_DUPLICATES": True,
    "TRIM_WHITESPACE": True,
    "CLEAN_TEXT": True,
    "CONVERT_DATES": True,
    "CONVERT_NUMBERS": True,
    "NUMERIC_THRESHOLD": 0.60,
    "TEXT_THRESHOLD": 0.80,
    "DATE_THRESHOLD": 0.80,
    "MAX_MISSING_PERCENTAGE": 0.50,
}

SCHEMA = {
    "cleaning": {
        "remove_duplicates": ("REMOVE_DUPLICATES", "boolean"),
        "trim_whitespace": ("TRIM_WHITESPACE", "boolean"),
        "clean_text": ("CLEAN_TEXT", "boolean"),
        "convert_dates": ("CONVERT_DATES", "boolean"),
        "convert_numbers": ("CONVERT_NUMBERS", "boolean"),
    },
    "detection": {
        "numeric_threshold": ("NUMERIC_THRESHOLD", "threshold"),
        "text_threshold": ("TEXT_THRESHOLD", "threshold"),
        "date_threshold": ("DATE_THRESHOLD", "threshold"),
    },
    "validation": {
        "max_missing_percentage": ("MAX_MISSING_PERCENTAGE", "threshold"),
    },
}


def reset_config():
    """Restore configurable values to their built-in defaults."""
    for name, value in DEFAULTS.items():
        setattr(config, name, value)


def load_config(path):
    """Read and validate a TOML file, returning config attribute values."""
    config_path = Path(path)
    try:
        with config_path.open("rb") as config_file:
            data = tomllib.load(config_file)
    except FileNotFoundError as error:
        raise ConfigurationError(
            f"configuration file not found: {config_path}"
        ) from error
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ConfigurationError(
            f"unable to read configuration file {config_path}: {error}"
        ) from error

    unknown_sections = set(data) - set(SCHEMA)
    if unknown_sections:
        names = ", ".join(sorted(unknown_sections))
        raise ConfigurationError(f"unknown configuration section(s): {names}")

    values = {}
    for section_name, section in data.items():
        if not isinstance(section, dict):
            raise ConfigurationError(
                f"configuration section [{section_name}] must be a table"
            )
        section_schema = SCHEMA[section_name]
        unknown_keys = set(section) - set(section_schema)
        if unknown_keys:
            names = ", ".join(sorted(unknown_keys))
            raise ConfigurationError(
                f"unknown key(s) in [{section_name}]: {names}"
            )

        for key, value in section.items():
            attribute, value_type = section_schema[key]
            if value_type == "boolean" and not isinstance(value, bool):
                raise ConfigurationError(
                    f"[{section_name}].{key} must be a boolean"
                )
            if value_type == "threshold":
                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not 0 <= value <= 1
                ):
                    raise ConfigurationError(
                        f"[{section_name}].{key} must be between 0 and 1"
                    )
                value = float(value)
            values[attribute] = value

    return values


def apply_config(values):
    """Apply validated values to the runtime configuration."""
    for name, value in values.items():
        setattr(config, name, value)
