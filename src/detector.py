import pandas as pd
from src.config import config


class DataTypeDetector:


    def detect_text_type(
        self,
        series: pd.Series
    ) -> str:

        sample = series.dropna().astype(str).str.strip()

        if sample.empty:
            return "text"

        sample = sample.head(20)

        email_matches = sample.str.contains(
            "@",
            regex=False
        ).sum()

        url_matches = sample.str.startswith(
            "http"
        ).sum()

        total = len(sample)

        if email_matches / total >= config.TEXT_THRESHOLD:
            return "email"

        if url_matches / total >= config.TEXT_THRESHOLD:
            return "url"

        return "text"


    def detect_column_type(
        self,
        series: pd.Series
    ) -> str:

        sample = series.dropna()

        if sample.empty:
            return "empty"

        if pd.api.types.is_datetime64_any_dtype(series):
            return "datetime"

        if pd.api.types.is_numeric_dtype(series):
            return "numeric"

        sample = sample.astype(str).str.strip()

        text_type = self.detect_text_type(sample)

        if text_type == "email":
            return "email"

        if text_type == "url":
            return "url"

        numeric = pd.to_numeric(
            sample,
            errors="coerce"
        )

        numeric_success_rate = (
            numeric.notna().sum() / len(sample)
        )

        if numeric_success_rate >= config.NUMERIC_THRESHOLD:

            # Preserve values such as 001, 002, 003
            if sample.str.match(
                r"^0\d+$"
            ).any():

                return "text"

            return "numeric"

        if self.looks_like_date(sample):
            return "datetime"

        return "text"


    def looks_like_date(
        self,
        series: pd.Series
    ) -> bool:

        sample = (
            series
            .dropna()
            .astype(str)
            .str.strip()
            .head(20)
        )

        if sample.empty:
            return False

        date_pattern = (
            r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$"
        )

        pattern_matches = sample.str.match(
            date_pattern
        )

        if pattern_matches.mean() < config.DATE_THRESHOLD:
            return False

        date_values = sample[pattern_matches]

        converted_dates = pd.to_datetime(
            date_values,
            errors="coerce"
        )

        valid_dates = converted_dates.notna()

        return (
            valid_dates.mean()
            >= config.DATE_THRESHOLD
        )