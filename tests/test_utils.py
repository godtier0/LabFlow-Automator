from pathlib import Path

from src.utils import (
    welcome,
    goodbye,
    get_output_file,
    get_input_files
)


def test_welcome(capsys):

    welcome()

    captured = capsys.readouterr()

    assert captured.out == "Welcome to LabFlow Automator!\n"


def test_goodbye(capsys):

    goodbye()

    captured = capsys.readouterr()

    assert captured.out == "Program finished successfully.\n"


def test_get_output_file_creates_correct_path(tmp_path):

    input_file = tmp_path / "plants.csv"

    output_path = tmp_path / "output"

    result = get_output_file(
        input_file,
        str(output_path)
    )

    assert result == output_path / "cleaned_plants.csv"

    assert output_path.exists()


def test_get_input_files_single_file(tmp_path):

    csv_file = tmp_path / "plants.csv"

    csv_file.write_text(
        "name,height\n"
        "Rose,10\n"
    )

    result = get_input_files(
        str(csv_file)
    )

    assert result == [csv_file]


def test_get_input_files_directory(tmp_path):

    first_file = tmp_path / "plants.csv"
    second_file = tmp_path / "animals.csv"

    first_file.write_text("name\nRose\n")
    second_file.write_text("name\nLion\n")

    result = get_input_files(
        str(tmp_path)
    )

    assert result == sorted(
        [first_file, second_file]
    )


def test_get_input_files_ignores_non_csv_files(tmp_path):

    csv_file = tmp_path / "plants.csv"
    txt_file = tmp_path / "notes.txt"

    csv_file.write_text("name\nRose\n")
    txt_file.write_text("some notes")

    result = get_input_files(
        str(tmp_path)
    )

    assert result == [csv_file]


def test_get_input_files_nonexistent_path(tmp_path):

    missing_path = tmp_path / "does_not_exist"

    result = get_input_files(
        str(missing_path)
    )

    assert result == []