import json

from datetime import datetime
from pathlib import Path
from src.config import config


class BatchReportGenerator:

    def __init__(self, report_dir="reports"):

        self.reports_folder = Path(report_dir)

        self.reports_folder.mkdir(
            parents=True,
            exist_ok=True
        )

    def generate(
        self,
        files_processed,
        files_succeeded,
        files_failed,
        rows_loaded,
        rows_exported,
        quality_issues,
        file_results,
        dry_run=False,
        overwrite=False,
        fail_fast=False
    ):

        report_lines = []

        report_lines.append(
            "\n" + "=" * 50
        )

        report_lines.append(
            "             BATCH PROCESSING REPORT"
        )

        report_lines.append(
            "=" * 50
        )

        report_lines.append(
            f"Files Processed : {files_processed}"
        )

        report_lines.append(
            f"Files Succeeded : {files_succeeded}"
        )

        report_lines.append(
            f"Files Failed    : {files_failed}"
        )

        report_lines.append("")

        report_lines.append(
            f"Rows Loaded     : {rows_loaded}"
        )

        report_lines.append(
            f"Rows Exported   : {rows_exported}"
        )

        report_lines.append(
            f"Quality Issues  : {quality_issues}"
        )

        report_lines.append("")

        report_lines.append(
            "========== RUN CONFIGURATION =========="
        )

        report_lines.append(
            f"Dry Run   : "
            f"{'Enabled' if dry_run else 'Disabled'}"
        )

        report_lines.append(
            f"Overwrite : "
            f"{'Enabled' if overwrite else 'Disabled'}"
        )

        report_lines.append(
            f"Fail Fast : "
            f"{'Enabled' if fail_fast else 'Disabled'}"
        )

        report_lines.append(
            "======================================="
        )

        report_lines.append("")


        report_lines.append(
            "========== FILE DETAILS =========="
        )

        for result in file_results:

            report_lines.append("")

            report_lines.append(
                f"File   : {result['file']}"
            )

            report_lines.append(
                f"Status : {result['status']}"
            )

            report_lines.append(
                f"Rows Loaded   : "
                f"{result['rows_loaded']}"
            )

            report_lines.append(
                f"Rows Exported : "
                f"{result['rows_exported']}"
            )

            report_lines.append(
                f"Issues        : "
                f"{result['issues']}"
            )

            if result["status"] == "SUCCESS":

                report_lines.append(
                    f"Output        : "
                    f"{result['output']}"
                )

            else:

                report_lines.append(
                    f"Error         : "
                    f"{result['error']}"
                )

            report_lines.append(
                "-" * 40
            )

        report_lines.append(
            "=" * 50
        )

        if files_failed > 0:

            report_lines.append(
                "Batch processing completed "
                "with failures."
            )

        elif quality_issues > 0:

            report_lines.append(
                "Batch processing completed "
                "with data quality issues."
            )

        else:

            report_lines.append(
                "Batch processing completed "
                "successfully."
            )

        report_lines.append(
            "=" * 50
        )

        return "\n".join(report_lines)

    def generate_json(
        self,
        files_processed,
        files_succeeded,
        files_failed,
        rows_loaded,
        rows_exported,
        quality_issues,
        file_results,
        dry_run=False,
        overwrite=False,
        fail_fast=False
    ):

        if files_failed > 0:
            status = "completed_with_failures"
        elif quality_issues > 0:
            status = "completed_with_quality_issues"
        else:
            status = "completed_successfully"

        return {
            "files": {
                "processed": files_processed,
                "succeeded": files_succeeded,
                "failed": files_failed
            },
            "rows": {
                "loaded": rows_loaded,
                "exported": rows_exported
            },
            "quality_issues": quality_issues,
            "configuration": {
                "dry_run": dry_run,
                "overwrite": overwrite,
                "fail_fast": fail_fast
            },
            "file_results": file_results,
            "status": status
        }

    def save_report(
        self,
        report_text
    ):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        report_file = self.reports_folder / (
            f"batch_report_{timestamp}.txt"
        )

        with open(
            report_file,
            "w"
        ) as file:

            file.write(report_text)

        if not config.QUIET:
            print(
            f"\nBatch report saved to "
            f"{report_file}"
        )

        return report_file

    def save_json_report(self, report_data):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S_%f"
        )

        report_file = self.reports_folder / (
            f"batch_report_{timestamp}.json"
        )

        with open(
            report_file,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                report_data,
                file,
                indent=4,
                default=str
            )

        if not config.QUIET:
            print(
                f"\nJSON batch report saved to "
                f"{report_file}"
            )

        return report_file
