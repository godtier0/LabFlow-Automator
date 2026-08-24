class DataInspector:

    def inspect(self, dataframe) -> None:
        
        print("=" * 40)
        print("DATASET INFORMATION")
        print("=" * 40)

        print(f"Rows: {dataframe.shape[0]}")
        print(f"Columns: {dataframe.shape[1]}")

        print("\nColumn Names:")

        for column in dataframe.columns:
            print(f"- {column}")

        print("\nPreview of the Data:")
        print(dataframe.head())

        print("\nMissing Values:")
        
        missing_values = dataframe.isnull().sum()

        if missing_values.sum() == 0:
            print("No missing values found.\n")

        else:

            print("Missing values detected!\n")

            for column, count in missing_values.items():

                if count > 0:

                    print(f"{column}: {count}")

        print("\nData Types:")

        for column, dtype in dataframe.dtypes.items():

            print(f"{column:>20} {dtype}")

        memory = dataframe.memory_usage(deep=True).sum()

        print(f"\nMemory Usage: {memory:,} bytes")

        print("\nColumn Type Summary:")

        print(
            dataframe.dtypes
            .value_counts()
        )