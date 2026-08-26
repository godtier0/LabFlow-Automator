import pandas as pd
import pytest

from src.loader import DataLoader


def test_valid_csv_loads(tmp_path):

    file_path = tmp_path / "plants.csv"

    file_path.write_text(
        "name,height\n"
        "Rose,10\n"
        "Fern,20\n"
    )

    loader = DataLoader()

    result = loader.load_csv(file_path)

    assert isinstance(result, pd.DataFrame)

    assert len(result) == 2

    assert list(result.columns) == [
        "name",
        "height"
    ]

    assert result.iloc[0]["name"] == "Rose"

    assert result.iloc[0]["height"] == 10


def test_missing_file_raises_error(tmp_path):

    file_path = tmp_path / "missing.csv"

    loader = DataLoader()

    with pytest.raises(
        FileNotFoundError,
        match="File not found:"
    ):
        loader.load_csv(file_path)


def test_empty_csv_raises_error(tmp_path):

    file_path = tmp_path / "empty.csv"

    file_path.write_text("")

    loader = DataLoader()

    with pytest.raises(
        ValueError,
        match="CSV file is empty:"
    ):
        loader.load_csv(file_path)


def test_malformed_csv_raises_error(monkeypatch, tmp_path):

    file_path = tmp_path / "bad.csv"

    file_path.write_text("name,height\nRose,10\n")

    def mock_read_csv(path):
        raise pd.errors.ParserError("Malformed CSV")

    monkeypatch.setattr(
        pd,
        "read_csv",
        mock_read_csv
    )

    loader = DataLoader()

    with pytest.raises(
        ValueError,
        match="Could not parse CSV file:"
    ):
        loader.load_csv(file_path)

def test_valid_xlsx_loads(tmp_path):
    file_path = tmp_path / "plants.xlsx"
    pd.DataFrame({"name": ["Rose", "Fern"], "height": [10, 20]}).to_excel(
        file_path, index=False, engine="openpyxl"
    )

    result = DataLoader().load(file_path)

    assert result.to_dict("records") == [
        {"name": "Rose", "height": 10},
        {"name": "Fern", "height": 20},
    ]


def test_unsupported_file_type_raises_error(tmp_path):
    file_path = tmp_path / "plants.txt"
    file_path.write_text("name\nRose\n")

    with pytest.raises(ValueError, match="Unsupported file type: plants.txt"):
        DataLoader().load(file_path)