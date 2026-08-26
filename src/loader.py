from pathlib import Path
import pandas as pd

class DataLoader:
    """Load supported tabular files into pandas DataFrames."""

    def load(self, file_path: Path) -> pd.DataFrame:
        """Load a CSV or XLSX file based on its extension."""

        file_path = Path(file_path)
        suffix = file_path.suffix.lower()

        if suffix == ".csv":
            return self.load_csv(file_path)

        if suffix == ".xlsx":
            return self.load_xlsx(file_path)

        raise ValueError(
            f"Unsupported file type: {file_path.name}. "
            "Supported types are .csv and .xlsx."
        )


    def load_csv(self, file_path: Path) -> pd.DataFrame:

        try:
            
            return pd.read_csv(file_path)

        except FileNotFoundError:
            
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        except pd.errors.EmptyDataError:

            raise ValueError(
                f"CSV file is empty: {file_path.name}"
            )

        except pd.errors.ParserError:

            raise ValueError(
                f"Could not parse CSV file: {file_path.name}"
            )

    def load_xlsx(self, file_path: Path) -> pd.DataFrame:
        """Load an XLSX workbook using openpyxl."""

        try:
            return pd.read_excel(file_path, engine="openpyxl")

        except FileNotFoundError:
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        except Exception as error:
            raise ValueError(
                f"Could not parse XLSX file: {file_path.name}"
            ) from error
