import pandas as pd

from src.cleaner import DataCleaner
from src.loader import DataLoader
from src.validator import DataValidator
from src.exporter import DataExporter
from src.utils import get_output_file
from app import main


def test_csv_cleaning_pipeline(tmp_path):

    # --------------------------------------------------
    # 1. Create an input CSV
    # --------------------------------------------------

    input_file = tmp_path / "plants.csv"

    dataframe = pd.DataFrame({
        "name": [" Rose ", "Fern", "Oak"],
        "height": ["10", "20", "30"]
    })

    dataframe.to_csv(
        input_file,
        index=False
    )

    # --------------------------------------------------
    # 2. Load
    # --------------------------------------------------

    loader = DataLoader()

    loaded = loader.load_csv(input_file)

    assert len(loaded) == 3

    # --------------------------------------------------
    # 3. Validate
    # --------------------------------------------------

    validator = DataValidator()

    assert validator.validate(loaded) is True

    # --------------------------------------------------
    # 4. Clean
    # --------------------------------------------------

    cleaner = DataCleaner(quiet=True)

    cleaned = cleaner.clean(loaded)

    # --------------------------------------------------
    # 5. Check cleaning actually happened
    # --------------------------------------------------

    assert cleaned["name"].tolist() == [
        "Rose",
        "Fern",
        "Oak"
    ]

    assert cleaned["height"].tolist() == [
        10,
        20,
        30
    ]

    # --------------------------------------------------
    # 6. Export
    # --------------------------------------------------

    output_file = get_output_file(
        input_file,
        tmp_path / "output"
    )

    exporter = DataExporter(quiet=True)

    exporter.save_csv(
        cleaned,
        output_file
    )

    # --------------------------------------------------
    # 7. Verify exported file
    # --------------------------------------------------

    assert output_file.exists()

    exported = pd.read_csv(output_file)

    assert len(exported) == 3

    assert exported["name"].tolist() == [
        "Rose",
        "Fern",
        "Oak"
    ]

    assert exported["height"].tolist() == [
        10,
        20,
        30
    ]


def test_main_processes_csv_end_to_end(tmp_path, monkeypatch):

    # --------------------------------------------------
    # 1. Create input directory
    # --------------------------------------------------

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    # --------------------------------------------------
    # 2. Create test CSV
    # --------------------------------------------------

    input_file = input_dir / "plants.csv"

    input_file.write_text(
        "name,height\n"
        " Rose ,10\n"
        "Fern,20\n"
        "Oak,30\n"
    )

    # --------------------------------------------------
    # 3. Create output/report directories
    # --------------------------------------------------

    output_dir = tmp_path / "output"
    report_dir = tmp_path / "reports"

    # --------------------------------------------------
    # 4. Simulate command-line arguments
    # --------------------------------------------------

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--output",
            str(output_dir),
            "--report-dir",
            str(report_dir),
            "--overwrite",
            "--quiet",
        ]
    )

    # --------------------------------------------------
    # 5. Run the actual application
    # --------------------------------------------------

    main()

    # --------------------------------------------------
    # 6. Verify cleaned CSV
    # --------------------------------------------------

    output_file = output_dir / "cleaned_plants.csv"

    assert output_file.exists()

    cleaned = pd.read_csv(output_file)

    assert len(cleaned) == 3

    assert cleaned["name"].tolist() == [
        "Rose",
        "Fern",
        "Oak"
    ]

    assert cleaned["height"].tolist() == [
        10,
        20,
        30
    ]

    # --------------------------------------------------
    # 7. Verify reports
    # --------------------------------------------------

    assert report_dir.exists()

    individual_reports = list(
        report_dir.glob("plants_report_*.txt")
    )

    batch_reports = list(
        report_dir.glob("batch_report_*.txt")
    )

    assert len(individual_reports) == 1

    assert len(batch_reports) == 1


def test_main_dry_run_does_not_export_csv(
    tmp_path,
    monkeypatch
):

    # --------------------------------------------------
    # 1. Create input directory
    # --------------------------------------------------

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    # --------------------------------------------------
    # 2. Create test CSV
    # --------------------------------------------------

    input_file = input_dir / "plants.csv"

    input_file.write_text(
        "name,height\n"
        " Rose ,10\n"
        "Fern,20\n"
        "Oak,30\n"
    )

    # --------------------------------------------------
    # 3. Create output/report directories
    # --------------------------------------------------

    output_dir = tmp_path / "output"
    report_dir = tmp_path / "reports"

    # --------------------------------------------------
    # 4. Simulate --dry-run
    # --------------------------------------------------

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--output",
            str(output_dir),
            "--report-dir",
            str(report_dir),
            "--dry-run",
            "--quiet",
        ]
    )

    # --------------------------------------------------
    # 5. Run application
    # --------------------------------------------------

    main()

    # --------------------------------------------------
    # 6. CSV must NOT be exported
    # --------------------------------------------------

    output_file = output_dir / "cleaned_plants.csv"

    assert not output_file.exists()

    # --------------------------------------------------
    # 7. Reports should still be generated
    # --------------------------------------------------

    assert report_dir.exists()

    individual_reports = list(
        report_dir.glob(
            "plants_report_*.txt"
        )
    )

    batch_reports = list(
        report_dir.glob(
            "batch_report_*.txt"
        )
    )

    assert len(individual_reports) == 1
    assert len(batch_reports) == 1



def test_main_does_not_overwrite_existing_output(
    tmp_path,
    monkeypatch
):

    # --------------------------------------------------
    # 1. Create input directory
    # --------------------------------------------------

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    # --------------------------------------------------
    # 2. Create input CSV
    # --------------------------------------------------

    input_file = input_dir / "plants.csv"

    input_file.write_text(
        "name,height\n"
        " Rose ,10\n"
        "Fern,20\n"
    )

    # --------------------------------------------------
    # 3. Create output directory
    # --------------------------------------------------

    output_dir = tmp_path / "output"
    output_dir.mkdir()

    # --------------------------------------------------
    # 4. Create an existing output file
    # --------------------------------------------------

    output_file = output_dir / "cleaned_plants.csv"

    original_content = (
        "name,height\n"
        "Original,999\n"
    )

    output_file.write_text(original_content)

    # --------------------------------------------------
    # 5. Create report directory
    # --------------------------------------------------

    report_dir = tmp_path / "reports"

    # --------------------------------------------------
    # 6. Run WITHOUT --overwrite
    # --------------------------------------------------

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--output",
            str(output_dir),
            "--report-dir",
            str(report_dir),
            "--quiet",
        ]
    )

    exit_code = main()

    # --------------------------------------------------
    # 7. Existing file must remain unchanged
    # --------------------------------------------------

    assert output_file.read_text() == original_content
    assert exit_code == 1



def test_main_overwrites_existing_output(
    tmp_path,
    monkeypatch
):

    # --------------------------------------------------
    # 1. Create input directory
    # --------------------------------------------------

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    # --------------------------------------------------
    # 2. Create input CSV
    # --------------------------------------------------

    input_file = input_dir / "plants.csv"

    input_file.write_text(
        "name,height\n"
        " Rose ,10\n"
        "Fern,20\n"
    )

    # --------------------------------------------------
    # 3. Create output directory
    # --------------------------------------------------

    output_dir = tmp_path / "output"
    output_dir.mkdir()

    # --------------------------------------------------
    # 4. Create an existing output file
    # --------------------------------------------------

    output_file = output_dir / "cleaned_plants.csv"

    output_file.write_text(
        "name,height\n"
        "Original,999\n"
    )

    # --------------------------------------------------
    # 5. Create report directory
    # --------------------------------------------------

    report_dir = tmp_path / "reports"

    # --------------------------------------------------
    # 6. Run WITH --overwrite
    # --------------------------------------------------

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(input_dir),
            "--output",
            str(output_dir),
            "--report-dir",
            str(report_dir),
            "--overwrite",
            "--quiet",
        ]
    )

    main()

    # --------------------------------------------------
    # 7. Verify output was replaced
    # --------------------------------------------------

    assert output_file.exists()

    cleaned = pd.read_csv(output_file)

    assert cleaned["name"].tolist() == [
        "Rose",
        "Fern"
    ]

    assert cleaned["height"].tolist() == [
        10,
        20
    ]



def test_main_processes_single_csv_file(
    tmp_path,
    monkeypatch
):

    # --------------------------------------------------
    # 1. Create input directory
    # --------------------------------------------------

    input_dir = tmp_path / "input"
    input_dir.mkdir()

    # --------------------------------------------------
    # 2. Create first CSV
    # --------------------------------------------------

    plants_file = input_dir / "plants.csv"

    plants_file.write_text(
        "name,height\n"
        " Rose ,10\n"
        "Fern,20\n"
    )

    # --------------------------------------------------
    # 3. Create second CSV
    # --------------------------------------------------

    animals_file = input_dir / "animals.csv"

    animals_file.write_text(
        "name,age\n"
        "Cat,5\n"
        "Dog,7\n"
    )

    # --------------------------------------------------
    # 4. Create output/report directories
    # --------------------------------------------------

    output_dir = tmp_path / "output"
    report_dir = tmp_path / "reports"

    # --------------------------------------------------
    # 5. Give LabFlow ONLY plants.csv
    # --------------------------------------------------

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(plants_file),
            "--output",
            str(output_dir),
            "--report-dir",
            str(report_dir),
            "--overwrite",
            "--quiet",
        ]
    )

    # --------------------------------------------------
    # 6. Run application
    # --------------------------------------------------

    main()

    # --------------------------------------------------
    # 7. plants.csv should be processed
    # --------------------------------------------------

    plants_output = (
        output_dir / "cleaned_plants.csv"
    )

    assert plants_output.exists()

    cleaned = pd.read_csv(plants_output)

    assert cleaned["name"].tolist() == [
        "Rose",
        "Fern"
    ]

    assert cleaned["height"].tolist() == [
        10,
        20
    ]

    # --------------------------------------------------
    # 8. animals.csv should NOT be processed
    # --------------------------------------------------

    animals_output = (
        output_dir / "cleaned_animals.csv"
    )

    assert not animals_output.exists()



def test_main_handles_missing_input_path(
    tmp_path,
    monkeypatch,
    capsys
):

    missing_file = tmp_path / "does_not_exist.csv"

    monkeypatch.setattr(
        "sys.argv",
        [
            "labflow",
            str(missing_file),
        ]
    )

    main()

    captured = capsys.readouterr()

    assert (
        f"Input path does not exist: {missing_file}"
        in captured.out
    )


def test_main_processes_single_xlsx_to_cleaned_csv(tmp_path, monkeypatch):
    input_file = tmp_path / "plants.xlsx"
    pd.DataFrame({"name": [" rose ", "fern"], "height": [10, 20]}).to_excel(
        input_file, index=False, engine="openpyxl"
    )
    output_dir = tmp_path / "output"
    report_dir = tmp_path / "reports"
    monkeypatch.setattr(
        "sys.argv",
        ["labflow", str(input_file), "--output", str(output_dir),
         "--report-dir", str(report_dir), "--quiet"]
    )

    assert main() == 0

    output_file = output_dir / "cleaned_plants.csv"
    assert output_file.exists()
    assert pd.read_csv(output_file)["name"].tolist() == ["Rose", "Fern"]
    assert len(list(report_dir.glob("plants_report_*.txt"))) == 1
    assert len(list(report_dir.glob("plants_report_*.json"))) == 1


def test_main_processes_mixed_csv_and_xlsx_directory(tmp_path, monkeypatch):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "animals.csv").write_text("name,age\ncat,5\n")
    pd.DataFrame({"name": ["rose"], "height": [10]}).to_excel(
        input_dir / "plants.xlsx", index=False, engine="openpyxl"
    )
    (input_dir / "notes.txt").write_text("ignored")
    output_dir = tmp_path / "output"
    monkeypatch.setattr(
        "sys.argv",
        ["labflow", str(input_dir), "--output", str(output_dir),
         "--report-dir", str(tmp_path / "reports"), "--quiet"]
    )

    assert main() == 0
    assert sorted(path.name for path in output_dir.iterdir()) == [
        "cleaned_animals.csv", "cleaned_plants.csv"
    ]