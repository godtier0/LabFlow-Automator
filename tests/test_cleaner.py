import pandas as pd

from src.cleaner import DataCleaner
from src.config import config


def test_remove_duplicates():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Alice"],
        "height": [10, 20, 10]
    })

    result = cleaner.clean(dataframe)

    assert len(result) == 2
    assert cleaner.get_statistics()["duplicates_removed"] == 1


def test_trim_whitespace():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "name": [" Alice ", " Bob ", " Charlie "]
    })

    result = cleaner.clean(dataframe)

    assert result["name"].tolist() == [
        "Alice",
        "Bob",
        "Charlie"
    ]

    assert cleaner.get_statistics()["whitespace_trimmed"] == 3


def test_clean_text_columns():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "name": ["alice", "bob", "charlie"]
    })

    result = cleaner.clean(dataframe)

    assert result["name"].tolist() == [
        "Alice",
        "Bob",
        "Charlie"
    ]

    assert cleaner.get_statistics()["text_columns_cleaned"] == 1


def test_clean_email_columns():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "email": [
            " JOHN@EXAMPLE.COM ",
            " MARY@EXAMPLE.COM "
        ]
    })

    result = cleaner.clean(dataframe)

    assert result["email"].tolist() == [
        "john@example.com",
        "mary@example.com"
    ]


def test_numeric_conversion():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "height": ["10", "20", "30"]
    })

    result = cleaner.clean(dataframe)

    assert result["height"].tolist() == [
        10,
        20,
        30
    ]

    assert cleaner.get_statistics()[
        "numeric_columns_converted"
    ] == 1


def test_invalid_numeric_value_creates_issue():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "height": ["10", "Twenty", "30"]
    })

    result = cleaner.clean(dataframe)

    issues = cleaner.get_issues()

    assert len(issues) == 1

    assert issues[0]["column"] == "height"

    assert issues[0]["value"] == "Twenty"

    assert issues[0]["issue"] == (
        "Could not convert value to numeric"
    )


def test_missing_values_create_issues():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Charlie"]
    })

    cleaner.clean(dataframe)

    issues = cleaner.get_issues()

    assert len(issues) == 1

    assert issues[0]["column"] == "name"

    assert issues[0]["issue"] == "Missing value"


def test_leading_zero_values_remain_text():

    cleaner = DataCleaner(quiet=True)

    dataframe = pd.DataFrame({
        "id": ["001", "002", "003"]
    })

    result = cleaner.clean(dataframe)

    assert result["id"].tolist() == [
        "001",
        "002",
        "003"
    ]


def test_duplicate_removal_can_be_disabled():

    cleaner = DataCleaner(quiet=True)

    original_setting = config.REMOVE_DUPLICATES

    try:

        config.REMOVE_DUPLICATES = False

        dataframe = pd.DataFrame({
            "name": ["Alice", "Alice", "Bob"]
        })

        result = cleaner.clean(dataframe)

        assert len(result) == 3

        assert cleaner.get_statistics()[
            "duplicates_removed"
        ] == 0

    finally:

        config.REMOVE_DUPLICATES = original_setting