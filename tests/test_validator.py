import pandas as pd
import pytest

from src.validator import DataValidator
from src.config import config


def test_valid_dataframe_passes():

    validator = DataValidator()

    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "age": [20, 25]
    })

    assert validator.validate(dataframe) is True


def test_empty_dataframe_fails():

    validator = DataValidator()

    dataframe = pd.DataFrame()

    with pytest.raises(
        ValueError,
        match="The dataset contains no rows."
    ):
        validator.validate(dataframe)


def test_duplicate_column_names_fail():

    validator = DataValidator()

    dataframe = pd.DataFrame(
        [
            ["Alice", 20],
            ["Bob", 25]
        ],
        columns=["name", "name"]
    )

    with pytest.raises(
        ValueError,
        match="Duplicate column names found."
    ):
        validator.validate(dataframe)


def test_blank_column_name_fails():

    validator = DataValidator()

    dataframe = pd.DataFrame({
        "": ["Alice", "Bob"],
        "age": [20, 25]
    })

    with pytest.raises(
        ValueError,
        match="Blank column name detected."
    ):
        validator.validate(dataframe)


def test_missing_values_below_threshold_pass():

    validator = DataValidator()

    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", None, "David"],
        "age": [20, 25, 30, 35]
    })

    assert validator.validate(dataframe) is True


def test_missing_values_above_threshold_fail():

    validator = DataValidator()

    dataframe = pd.DataFrame({
        "name": ["Alice", None, None, None],
        "age": [20, 25, 30, 35]
    })

    with pytest.raises(
        ValueError,
        match="name contains 75.0% missing values."
    ):
        validator.validate(dataframe)


def test_missing_values_at_threshold_pass():

    validator = DataValidator()

    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", None, None],
        "age": [20, 25, 30, 35]
    })

    assert validator.validate(dataframe) is True