from datetime import datetime
from pathlib import Path
from src.config import config


class ReportGenerator:

    def __init__(self, report_dir="reports"):

        self.reports_folder = Path(report_dir)

        self.reports_folder.mkdir(
            parents=True,
            exist_ok=True
        )


    def generate(
        self,
        rows_before,
        rows_after,
        missing_values,
        filename,
        input_filename,
        statistics,
        issues,
        config,
        dry_run=False,
        overwrite=False
    ):

        report_lines = []


        affected_rows = set()

        for issue in issues:

            affected_rows.add(
                issue["row"]
            )

        rows_with_issues = len(affected_rows)

        clean_rows = rows_before - rows_with_issues

        if rows_before > 0:

            quality_score = (
                clean_rows / rows_before
            ) * 100

        else:

            quality_score = 0


        report_lines.append("\n" + "=" * 45)
        report_lines.append("           PROCESSING REPORT")
        report_lines.append("=" * 45)

        report_lines.append(
            f"Rows Loaded     : {rows_before}"
        )

        report_lines.append(
            f"Rows Exported   : {rows_after}"
        )

        report_lines.append("")

        report_lines.append(
            f"Duplicates Removed        : "
            f"{statistics['duplicates_removed']}"
        )

        report_lines.append(
            f"Whitespaces Trimmed       : "
            f"{statistics['whitespace_trimmed']}"
        )

        report_lines.append(
            f"Text Columns Cleaned      : "
            f"{statistics['text_columns_cleaned']}"
        )

        report_lines.append(
            f"Date Columns Converted    : "
            f"{statistics['date_columns_converted']}"
        )

        report_lines.append(
            f"Numeric Columns Converted : "
            f"{statistics['numeric_columns_converted']}"
        )

        report_lines.append("")

        report_lines.append(
            f"Missing Values            : {missing_values}"
        )

        report_lines.append("")


        report_lines.append(
            "========== PROCESSING CONFIGURATION =========="
        )

        report_lines.append(
            f"Remove Duplicates       : "
            f"{'Enabled' if config.REMOVE_DUPLICATES else 'Disabled'}"
        )

        report_lines.append(
            f"Trim Whitespace         : "
            f"{'Enabled' if config.TRIM_WHITESPACE else 'Disabled'}"
        )

        report_lines.append(
            f"Clean Text              : "
            f"{'Enabled' if config.CLEAN_TEXT else 'Disabled'}"
        )

        report_lines.append(
            f"Convert Dates           : "
            f"{'Enabled' if config.CONVERT_DATES else 'Disabled'}"
        )

        report_lines.append(
            f"Convert Numbers         : "
            f"{'Enabled' if config.CONVERT_NUMBERS else 'Disabled'}"
        )

        report_lines.append(
            f"Dry Run                 : "
            f"{'Enabled' if dry_run else 'Disabled'}"
        )

        report_lines.append(
            f"Overwrite               : "
            f"{'Enabled' if overwrite else 'Disabled'}"
        )

        report_lines.append(
            "==============================================="
        )

        report_lines.append("")


        report_lines.append(
            "========== DATA QUALITY SUMMARY =========="
        )

        report_lines.append(
            f"Total Rows               : {rows_before}"
        )

        report_lines.append(
            f"Total Rows Exported      : {rows_after}"
        )

        report_lines.append(
            f"Missing Values           : {missing_values}"
        )

        report_lines.append(
            f"Data Quality Issues      : {len(issues)}"
        )

        report_lines.append(
            f"Rows With Issues         : {rows_with_issues}"
        )

        report_lines.append(
            f"Clean Rows               : {clean_rows}"
        )

        report_lines.append(
            f"Data Quality Score       : {quality_score:.1f}%"
        )

        report_lines.append(
            "==========================================="
        )


        report_lines.append(
            "\n========== DATA QUALITY ISSUES =========="
        )

        if not issues:

            report_lines.append(
                "No data quality issues detected."
            )

        else:

            report_lines.append(
                f"Issues Found: {len(issues)}"
            )

            for issue in issues:

                report_lines.append(
                    f"Column : {issue['column']}"
                )

                report_lines.append(
                    f"Row    : {issue['row']}"
                )

                report_lines.append(
                    f"Value  : {issue['value']}"
                )

                report_lines.append(
                    f"Issue  : {issue['issue']}"
                )

                report_lines.append("-" * 40)

        report_lines.append(
            "========================================="
        )

        report_lines.append(
            f"Input File            : {input_filename}"
        )

        report_lines.append(
            f"Output File             : {filename}"
        )

        report_lines.append("=" * 45)

        if rows_before == 0:

            report_lines.append(
                "No data was processed."
            )

        elif issues:

            report_lines.append(
                "Processing completed with data quality issues."
            )

        else:

            report_lines.append(
                "Processing completed successfully."
            )

        report_lines.append("=" * 45)

        report_text = "\n".join(report_lines)

        if not config.QUIET:

            print(report_text)

        return report_text


    def save_report(self, report_text, input_filename):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S_%f"
        )

        input_name = Path(input_filename).stem

        report_file = self.reports_folder / (
            f"{input_name}_report_{timestamp}.txt"
        )

        with open(report_file, "w", encoding="utf-8") as file:

            file.write(report_text)

        if not config.QUIET:

            print(f"\nReport saved to {report_file}")

        return report_file
