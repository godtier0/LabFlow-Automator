from src.loader import DataLoader
from src.inspector import DataInspector
from src.cleaner import DataCleaner
from src.exporter import DataExporter
from src.report import ReportGenerator
from src.batch_report import BatchReportGenerator
from src.logger import LabLogger
from src.utils import get_input_files, get_output_file
from src.validator import DataValidator
from src.arguments import CLIArguments
from src.config import apply_config, config, reset_config
from pathlib import Path
import sys



def main():

    arguments = CLIArguments()

    args = arguments.parse()

    reset_config()
    apply_config(args.config_values)

    if args.verbose and not args.quiet:
        print("Verbose mode: Enabled")

    loader = DataLoader()

    inspector = DataInspector()

    cleaner = DataCleaner(quiet=args.quiet)

    exporter = DataExporter(quiet=args.quiet)

    report = ReportGenerator(args.report_dir)

    batch_report = BatchReportGenerator(
    args.report_dir)

    logger = LabLogger()

    validator = DataValidator()

    if args.no_duplicates:
        config.REMOVE_DUPLICATES = False

    if args.no_whitespace:
        config.TRIM_WHITESPACE = False

    if args.no_text_cleaning:
        config.CLEAN_TEXT = False

    if args.no_date_conversion:
        config.CONVERT_DATES = False

    if args.no_number_conversion:
        config.CONVERT_NUMBERS = False

    config.QUIET = args.quiet


    if not args.quiet:

        print("\n========== LABFLOW CONFIGURATION ==========")

        print(
            f"Remove Duplicates : "
            f"{'Enabled' if config.REMOVE_DUPLICATES else 'Disabled'}"
        )

        print(
            f"Trim Whitespace   : "
            f"{'Enabled' if config.TRIM_WHITESPACE else 'Disabled'}"
        )

        print(
            f"Clean Text        : "
            f"{'Enabled' if config.CLEAN_TEXT else 'Disabled'}"
        )

        print(
            f"Convert Dates     : "
            f"{'Enabled' if config.CONVERT_DATES else 'Disabled'}"
        )

        print(
            f"Convert Numbers   : "
            f"{'Enabled' if config.CONVERT_NUMBERS else 'Disabled'}"
        )

        print(
            f"Dry Run           : "
            f"{'Enabled' if args.dry_run else 'Disabled'}"
        )

        print("============================================")


    logger.info("Program started.")

    logger.info(
        f"Input path: {args.path}"
    )

    logger.info(
        f"Output directory: {args.output}"
    )

    logger.info(
        f"Report directory: {args.report_dir}"
    )

    logger.info(
        f"Dry-run mode: {'Enabled' if args.dry_run else 'Disabled'}"
    )

    input_files = get_input_files(args.path)

    if len(input_files) == 0:

        input_path = Path(args.path)

        if not input_path.exists():

            message = f"Input path does not exist: {args.path}"

        elif input_path.is_dir():

            message = f"No CSV or XLSX files found in: {args.path}"

        else:

            message = f"Unable to process input: {args.path}"

        if not args.quiet:

            print(message)

        logger.info(message)

        return 1

    files_processed = 0

    files_succeeded = 0

    files_failed = 0

    successful_files = []

    failed_files = []

    file_results = []


    total_rows_loaded = 0

    total_rows_exported = 0

    total_quality_issues = 0


    total_duplicates_removed = 0

    total_whitespace_trimmed = 0

    total_text_columns_cleaned = 0

    total_date_columns_converted = 0

    total_numeric_columns_converted = 0

    total_missing_values = 0


    for input_file in input_files:

        files_processed += 1

        original_dataset = None
        dataset =  None

        try:

            logger.info(f"Processing {input_file.name}")

            if not args.quiet:

                print("\n" + "=" * 60)
                print(f"Processing: {input_file.name}")
                print("=" * 60)

            original_dataset = loader.load(input_file)

            total_rows_loaded += len(original_dataset)

            logger.info(
                f"Successfully loaded {input_file.name}"
            )

            dataset = original_dataset.copy()

            validator.validate(dataset)

            logger.info(
                f"{input_file.name} passed validation."
            )

            if args.verbose and not args.quiet:
                inspector.inspect(dataset)

            dataset = cleaner.clean(dataset)

            statistics = cleaner.get_statistics()
            issues = cleaner.get_issues()

            total_duplicates_removed += (
                statistics["duplicates_removed"]
            )

            total_whitespace_trimmed += (
                statistics["whitespace_trimmed"]
            )

            total_text_columns_cleaned += (
                statistics["text_columns_cleaned"]
            )

            total_date_columns_converted += (
                statistics["date_columns_converted"]
            )

            total_numeric_columns_converted += (
                statistics["numeric_columns_converted"]
            )

            total_missing_values += (
                original_dataset.isnull().sum().sum()
            )

            total_quality_issues += len(issues)



            if args.verbose and not args.quiet:
                print("\nAfter Cleaning:\n")
                inspector.inspect(dataset)

            output_file = get_output_file(
                input_file,
                args.output
            )

            if (
                output_file.exists()
                and not args.overwrite
                and not args.dry_run
            ):

                raise FileExistsError(
                    f"Output file already exists: {output_file}. "
                    f"Use --overwrite to replace it."
                )

            if args.dry_run:

                if not args.quiet:

                    print("\nDRY RUN MODE")
                    print(
                        f"Would export : {output_file}"
                    )

                logger.info(
                    f"DRY RUN: Skipped export of "
                    f"{output_file.name}"
                )

            else:

                exporter.save_csv(
                    dataset,
                    output_file
                )

                logger.info(
                    f"Successfully exported "
                    f"{output_file.name}"
                )

            files_succeeded += 1

            successful_files.append(input_file.name)

            file_results.append({
                "file": input_file.name,
                "status": "SUCCESS",
                "rows_loaded": len(original_dataset),
                "rows_exported": (
                    0 if args.dry_run else len(dataset)
                ),
                "issues": len(cleaner.get_issues()),
                "output": str(output_file)
            })

            if not args.dry_run:

                total_rows_exported += len(dataset)

            report_text = report.generate(
                rows_before=len(original_dataset),
                rows_after=(
                    0 if args.dry_run else len(dataset)
                ),
                missing_values=original_dataset.isnull().sum().sum(),
                filename=output_file,
                input_filename=input_file,
                statistics=cleaner.get_statistics(),
                issues=cleaner.get_issues(),
                config=config,
                dry_run=args.dry_run,
                overwrite=args.overwrite
            )

            report.save_report(
                report_text,
                input_file
            )

            report_data = report.generate_json(
                rows_before=len(original_dataset),
                rows_after=(
                    0 if args.dry_run else len(dataset)
                ),
                missing_values=original_dataset.isnull().sum().sum(),
                filename=output_file,
                input_filename=input_file,
                statistics=cleaner.get_statistics(),
                issues=cleaner.get_issues(),
                config=config,
                dry_run=args.dry_run,
                overwrite=args.overwrite
            )

            report.save_json_report(
                report_data,
                input_file
            )

        except Exception as error:

            logger.error(
                f"{input_file.name} failed: {error}"
            )

            files_failed += 1

            failed_files.append(
                (input_file.name, str(error))
            )

            file_results.append({
                "file": input_file.name,
                "status": "FAILED",
                "rows_loaded": (
                    len(original_dataset)
                    if original_dataset is not None
                    else 0
                ),
                "rows_exported": 0,
                "issues": (
                    len(cleaner.get_issues())
                    if dataset is not None
                    else 0
                ),
                "output": None,
                "error": str(error)
            })

            if not args.quiet:

                print("\n" + "!" * 60)
                print(f"FAILED: {input_file.name}")
                print(f"Reason: {error}")
                if args.fail_fast:
                    print("Stopping because --fail-fast was used.")
                else:
                    print("Continuing with next file...")
                print("!" * 60)

            if args.fail_fast:
                logger.info("Stopping after first failure (--fail-fast).")
                break


    if not args.quiet:

        print("\n" + "=" * 60)
        print("RUN SUMMARY")
        print("=" * 60)

        print(f"Files Processed : {files_processed}")
        print(f"Files Succeeded : {files_succeeded}")
        print(f"Files Failed    : {files_failed}")

        print()

        print("Successful Files:")

        if successful_files:

            for filename in successful_files:

                print(f"  - {filename}")

        else:

            print("  None")

        print()

        print("Failed Files:")

        if failed_files:

            for filename, error in failed_files:

                print(f"  - {filename}")
                print(f"    Reason: {error}")

        else:

            print("  None")

        print()

        print(f"Rows Loaded     : {total_rows_loaded}")
        print(f"Rows Exported   : {total_rows_exported}")

        print()

        print(
            f"Duplicates Removed        : "
            f"{total_duplicates_removed}"
        )

        print(
            f"Whitespaces Trimmed       : "
            f"{total_whitespace_trimmed}"
        )

        print(
            f"Text Columns Cleaned      : "
            f"{total_text_columns_cleaned}"
        )

        print(
            f"Date Columns Converted    : "
            f"{total_date_columns_converted}"
        )

        print(
            f"Numeric Columns Converted : "
            f"{total_numeric_columns_converted}"
        )

        print(
            f"Missing Values            : "
            f"{total_missing_values}"
        )

        print(
            f"Quality Issues            : "
            f"{total_quality_issues}"
        )

        print("=" * 60)

    if not args.quiet:

        print("\n" + "=" * 60)
        print("BATCH PROCESSING DETAILS")
        print("=" * 60)

        for result in file_results:

            print(f"\nFile   : {result['file']}")
            print(f"Status : {result['status']}")

            print(
                f"Rows Loaded  : "
                f"{result['rows_loaded']}"
            )

            print(
                f"Rows Exported: "
                f"{result['rows_exported']}"
            )

            print(
                f"Issues       : "
                f"{result['issues']}"
            )

            if result["status"] == "SUCCESS":

                print(
                    f"Output       : "
                    f"{result['output']}"
                )

            else:

                print(
                    f"Error        : "
                    f"{result['error']}"
                )

        print("=" * 60)

    batch_report_text = batch_report.generate(
        files_processed=files_processed,
        files_succeeded=files_succeeded,
        files_failed=files_failed,
        rows_loaded=total_rows_loaded,
        rows_exported=total_rows_exported,
        quality_issues=total_quality_issues,
        file_results=file_results,
        dry_run=args.dry_run,
        overwrite=args.overwrite,
        fail_fast=args.fail_fast
    )

    if not args.quiet:
        print(batch_report_text)

    batch_report.save_report(
        batch_report_text
    )

    batch_report_data = batch_report.generate_json(
        files_processed=files_processed,
        files_succeeded=files_succeeded,
        files_failed=files_failed,
        rows_loaded=total_rows_loaded,
        rows_exported=total_rows_exported,
        quality_issues=total_quality_issues,
        file_results=file_results,
        dry_run=args.dry_run,
        overwrite=args.overwrite,
        fail_fast=args.fail_fast
    )

    batch_report.save_json_report(
        batch_report_data
    )

    logger.info(
        f"Run summary | "
        f"Files processed: {files_processed} | "
        f"Succeeded: {files_succeeded} | "
        f"Failed: {files_failed} | "
        f"Rows loaded: {total_rows_loaded} | "
        f"Rows exported: {total_rows_exported} | "
        f"Quality issues: {total_quality_issues}"
    )

    logger.info("Program finished.")

    return 1 if files_failed else 0

if __name__ == "__main__":
    sys.exit(main())
