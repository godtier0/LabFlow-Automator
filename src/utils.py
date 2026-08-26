from pathlib import Path

def welcome() -> None:
    """Display the application welcome message."""
    print("Welcome to LabFlow Automator!")


def goodbye() -> None:
    """Display the application completion message."""
    print("Program finished successfully.")


def get_output_file(input_file: Path, output_path: str = "data/output") -> Path:
    """Return the output path for a cleaned CSV file."""

    output_folder = Path(output_path)

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    return output_folder / f"cleaned_{input_file.stem}.csv"


def get_input_files(path: str ="data/incoming") -> list[Path]:
    """Return supported CSV and XLSX files from a path or directory."""

    path = Path(path)

    if path.is_file() and path.suffix.lower() in {".csv", ".xlsx"}:

        return [path]

    if path.is_dir():

        return sorted(
            file_path
            for file_path in path.iterdir()
            if file_path.is_file()
            and file_path.suffix.lower() in {".csv", ".xlsx"}
        )

    return []
