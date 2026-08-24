from src.config import config

class DataValidator:


    def validate(self, dataframe):

        self.validate_empty_dataframe(dataframe)

        self.validate_duplicate_columns(dataframe)

        self.validate_blank_column_names(dataframe)

        self.validate_missing_values(dataframe)

        return True


    def validate_empty_dataframe(self, dataframe):

        if dataframe.empty:

            raise ValueError(
                "The dataset contains no rows."
            )


    def validate_duplicate_columns(self, dataframe):

        duplicated = dataframe.columns.duplicated()

        if duplicated.any():

            raise ValueError(
                "Duplicate column names found."
            )


    def validate_blank_column_names(self, dataframe):

        for column in dataframe.columns:

            if str(column).strip() == "":

                raise ValueError(
                    "Blank column name detected."
                )


    def validate_missing_values(self, dataframe):

        for column in dataframe.columns:

            missing_percentage = (
                dataframe[column]
                .isna()
                .mean()
            )

            if missing_percentage > config.MAX_MISSING_PERCENTAGE:

                percentage = missing_percentage * 100

                raise ValueError(

                    f"{column} contains "
                    f"{percentage:.1f}% missing values."
                )