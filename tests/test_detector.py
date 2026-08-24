import pandas as pd

from src.detector import DataTypeDetector


def test_detect_numeric_column():

    detector = DataTypeDetector()

    series = pd.Series([10, 20, 30, 40])

    result = detector.detect_column_type(series)

    assert result == "numeric"


def test_detect_date_column():

    detector = DataTypeDetector()

    series = pd.Series([
        "2026-01-01",
        "2026-02-01",
        "2026-03-01"
    ])

    result = detector.detect_column_type(series)

    assert result == "datetime"


def test_detect_email_column():

    detector = DataTypeDetector()

    series = pd.Series([
        "john@example.com",
        "mary@example.com",
        "test@example.com"
    ])

    result = detector.detect_column_type(series)

    assert result == "email"


def test_detect_url_column():

    detector = DataTypeDetector()

    series = pd.Series([
        "https://example.com",
        "https://google.com",
        "https://github.com"
    ])

    result = detector.detect_column_type(series)

    assert result == "url"


def test_detect_text_column():

    detector = DataTypeDetector()

    series = pd.Series([
        "apple",
        "banana",
        "orange"
    ])

    result = detector.detect_column_type(series)

    assert result == "text"


def test_preserve_leading_zero_values():

    detector = DataTypeDetector()

    series = pd.Series([
        "001",
        "002",
        "003"
    ])

    result = detector.detect_column_type(series)

    assert result == "text"