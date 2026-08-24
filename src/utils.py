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

    return output_folder / f"cleaned_{input_file.name}"


def get_input_files(path: str ="data/incoming") -> list[Path]:
    """Return CSV files from a file path or directory."""

    path = Path(path)

    if path.is_file():

        return [path]

    if path.is_dir():

        return sorted(path.glob("*.csv"))

    return []