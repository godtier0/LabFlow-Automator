import pandas as pd
from src.detector import DataTypeDetector
from src.config import config

class DataCleaner:


    def __init__(self, quiet=False) -> None:

        self.detector = DataTypeDetector()

        self.quiet = quiet

        self.statistics = {

            "duplicates_removed": 0,

            "text_columns_cleaned": 0,

            "numeric_columns_converted": 0,

            "date_columns_converted": 0,

            "whitespace_trimmed": 0
        }

        self.issues = []

    # ===============================
    # PUBLIC CLEANING METHODS
    # ===============================

    def remove_duplicates(self, dataframe: pd.DataFrame) -> pd.DataFrame:

        rows_before = len(dataframe)

        cleaned_data = dataframe.drop_duplicates()

        rows_after = len(cleaned_data)

        duplicates_removed = rows_before - rows_after

        self.statistics["duplicates_removed"] = duplicates_removed

        if not self.quiet:

            print(f"Rows before cleaning: {rows_before}")
            print(f"Rows after cleaning: {rows_after}")
        
            if duplicates_removed == 0:
                print("No duplicate records found.")

            else:
                print(
                    f"Removed {duplicates_removed} "
                    f"duplicate record(s)."
                )

        return cleaned_data


    def trim_whitespace(self, dataframe: pd.DataFrame) -> pd.DataFrame:

        object_columns = [
            column for column in dataframe.columns
            if pd.api.types.is_object_dtype(dataframe[column].dtype)
            or pd.api.types.is_string_dtype(dataframe[column].dtype)
        ]

        for column in object_columns:

            before = dataframe[column].copy()

            dataframe[column] = (
                dataframe[column]
                .str.strip()
            )

            changes = (
                before.notna()
                & dataframe[column].notna()
                & (before != dataframe[column])
            ).sum()

            self.statistics["whitespace_trimmed"] += changes

        if not self.quiet:
            
            print("Whitespaces removed from text columns.")

        return dataframe


    def clean_text_columns(self, dataframe: pd.DataFrame) -> pd.DataFrame:

        object_columns = [
            column for column in dataframe.columns
            if pd.api.types.is_object_dtype(dataframe[column].dtype)
            or pd.api.types.is_string_dtype(dataframe[column].dtype)
        ]

        for column in object_columns:

            text_type = self.detector.detect_text_type(
                dataframe[column]
            )

            if text_type == "text":

                dataframe[column] = (
                    dataframe[column]
                    .str.title()
                )

                self.statistics["text_columns_cleaned"] += 1

            elif text_type == "email":

                dataframe[column] = (
                    dataframe[column]
                    .str.strip()
                    .str.lower()
                )

                self.statistics["text_columns_cleaned"] += 1

            elif text_type == "url":

                dataframe[column] = (
                    dataframe[column]
                    .str.strip()
                )

                self.statistics["text_columns_cleaned"] += 1

        if not self.quiet:
            print("Text columns cleaned.")

        return dataframe
    

    def convert_columns_by_type(
        self,
        dataframe: pd.DataFrame
    ) -> pd.DataFrame:

        for column in dataframe.columns:

            column_type = self.detector.detect_column_type(
                dataframe[column]
            )

            if column_type == "numeric" and config.CONVERT_NUMBERS:

                converted = pd.to_numeric(
                    dataframe[column],
                    errors="coerce"
                )

                invalid_values = (
                    dataframe[column].notna()
                    & converted.isna()
                )

                for index in dataframe.index[invalid_values]:

                    self.add_issue(
                        column=column,
                        row=index,
                        value=dataframe.loc[index, column],
                        issue="Could not convert value to numeric"
                    )

                dataframe[column] = converted

                self.statistics[
                    "numeric_columns_converted"
                ] += 1

                if not self.quiet:
                    print(
                        f"{column} detected as numeric."
                    )

            elif column_type == "datetime" and config.CONVERT_DATES:

                converted = pd.to_datetime(
                    dataframe[column],
                    errors="coerce"
                )

                dataframe[column] = converted

                self.statistics[
                    "date_columns_converted"
                ] += 1

                if not self.quiet:
                    print(
                        f"{column} detected as datetime."
                    )

        return dataframe


    def get_statistics(self) -> dict:

        return self.statistics.copy()

    def get_issues(self):

        return self.issues.copy()


    def reset_statistics(self) -> None:

        self.statistics = {

            "duplicates_removed": 0,
            "text_columns_cleaned": 0,
            "numeric_columns_converted": 0,
            "date_columns_converted": 0,
            "whitespace_trimmed": 0
        }

        self.issues = []


    def add_issue(
        self,
        column: str,
        row: int,
        value,
        issue: str
    ) -> None:

        self.issues.append({
            "column": column,
            "row": row,
            "value": value,
            "issue": issue
        })


    def detect_missing_values(
        self,
        dataframe: pd.DataFrame
    ) -> None:

        for column in dataframe.columns:

            missing_rows = dataframe.index[
                dataframe[column].isna()
            ]

            for index in missing_rows:

                self.add_issue(
                    column=column,
                    row=index,
                    value=None,
                    issue="Missing value"
                )


# =====================
# MAIN PIPELINE
# =====================

    def clean(self, dataframe: pd.DataFrame) -> pd.DataFrame:

        self.reset_statistics()

        self.detect_missing_values(dataframe)

        if config.REMOVE_DUPLICATES:
            dataframe = self.remove_duplicates(dataframe)

        if config.TRIM_WHITESPACE:
            dataframe = self.trim_whitespace(dataframe)

        if config.CLEAN_TEXT:
            dataframe = self.clean_text_columns(dataframe)

        if config.CONVERT_DATES or config.CONVERT_NUMBERS:
            dataframe = self.convert_columns_by_type(
                dataframe
            )

        return dataframe
