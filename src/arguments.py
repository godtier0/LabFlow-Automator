import argparse

from src.config import ConfigurationError, load_config
from src.version import __version__


class CLIArguments:
    """Handles command-line arguments for LabFlow Automator."""

    def parse(self):
        """Parse and return command-line arguments."""

        parser = argparse.ArgumentParser(
            description="LabFlow Automator - CSV data cleaning and validation tool"
        )

        parser.add_argument(
            "path",
            nargs="?",
            default="data/incoming",
            help="CSV file or folder to process"
        )

        parser.add_argument(
            "--no-duplicates",
            action="store_true",
            help="Disable duplicate removal"
        )

        parser.add_argument(
            "--no-whitespace",
            action="store_true",
            help="Disable whitespace trimming"
        )

        parser.add_argument(
            "--no-text-cleaning",
            action="store_true",
            help="Disable text cleaning"
        )

        parser.add_argument(
            "--no-date-conversion",
            action="store_true",
            help="Disable date conversion"
        )

        parser.add_argument(
            "--no-number-conversion",
            action="store_true",
            help="Disable numeric conversion"
        )

        parser.add_argument(
            "--output",
            default="data/output",
            help="Folder where cleaned CSV files will be saved"
        )

        parser.add_argument(
            "--report-dir",
            default="reports",
            help="Folder where processing reports will be saved"
        )

        parser.add_argument(
            "--verbose",
            action="store_true",
            help="Show detailed dataset information"
        )

        parser.add_argument(
            "--quiet",
            action="store_true",
            help="Suppress detailed terminal output"
        )

        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview processing without exporting files"
        )

        parser.add_argument(
            "--overwrite",
            action="store_true",
            help="Allow existing output files to be overwritten"
        )

        parser.add_argument(
            "--config",
            metavar="PATH",
            help="Load cleaning and threshold settings from a TOML file"
        )

        parser.add_argument(
            "--fail-fast",
            action="store_true",
            help="Stop processing after the first file failure"
        )

        parser.add_argument(
            "--version",
            action="version",
            version=f"LabFlow Automator {__version__}"
        )

        args = parser.parse_args()
        args.config_values = {}
        if args.config:
            try:
                args.config_values = load_config(args.config)
            except ConfigurationError as error:
                parser.error(str(error))
        return args
