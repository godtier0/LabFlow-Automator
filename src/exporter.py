from src.config import config

class DataExporter:

    def __init__(self, quiet=False):
        self.quiet = quiet

    def save_csv(self, dataframe, filename):

        dataframe.to_csv(
            filename,
            index=config.EXPORT_INDEX
        )

        rows_exported = len(dataframe)

        if not self.quiet:

            print("\n========== EXPORT SUMMARY ==========")
            print(f"Status       : Success")
            print(f"Rows Exported: {rows_exported}")
            print(f"Output File  : {filename}")
            print("====================================")