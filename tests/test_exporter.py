import pandas as pd

from src.exporter import DataExporter
from src.config import config


def test_save_csv_creates_file(tmp_path):

    dataframe = pd.DataFrame({
        "name": ["Rose", "Fern"],
        "height": [10, 20]
    })

    output_file = tmp_path / "cleaned.csv"

    exporter = DataExporter(quiet=True)

    exporter.save_csv(dataframe, output_file)

    assert output_file.exists()


def test_save_csv_preserves_data(tmp_path):

    dataframe = pd.DataFrame({
        "name": ["Rose", "Fern"],
        "height": [10, 20]
    })

    output_file = tmp_path / "cleaned.csv"

    exporter = DataExporter(quiet=True)

    exporter.save_csv(dataframe, output_file)

    result = pd.read_csv(output_file)

    pd.testing.assert_frame_equal(
        result,
        dataframe
    )


def test_save_csv_respects_export_index_setting(tmp_path):

    dataframe = pd.DataFrame({
        "name": ["Rose", "Fern"],
        "height": [10, 20]
    })

    output_file = tmp_path / "cleaned.csv"

    original_setting = config.EXPORT_INDEX

    try:

        config.EXPORT_INDEX = False

        exporter = DataExporter(quiet=True)

        exporter.save_csv(
            dataframe,
            output_file
        )

        result = pd.read_csv(output_file)

        assert list(result.columns) == [
            "name",
            "height"
        ]

    finally:

        config.EXPORT_INDEX = original_setting


def test_save_csv_exports_all_rows(tmp_path):

    dataframe = pd.DataFrame({
        "name": ["Rose", "Fern", "Mango"],
        "height": [10, 20, 30]
    })

    output_file = tmp_path / "cleaned.csv"

    exporter = DataExporter(quiet=True)

    exporter.save_csv(
        dataframe,
        output_file
    )

    result = pd.read_csv(output_file)

    assert len(result) == 3