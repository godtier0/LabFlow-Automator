from pathlib import Path
import pandas as pd

class DataLoader:
    """Loads CSV files into pandas DataFrames."""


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