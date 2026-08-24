import logging
from pathlib import Path


class LabLogger:

    def __init__(self, log_file="logs/Labflow.log"):

        log_path = Path(log_file)

        log_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.logger = logging.getLogger("Labflow")

        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:

            file_handler = logging.FileHandler(
                log_path
            )

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            )

            file_handler.setFormatter(
                formatter
            )

            self.logger.addHandler(
                file_handler
            )

    def info(self, message):

        self.logger.info(message)

    def warning(self, message):

        self.logger.warning(message)

    def error(self, message):

        self.logger.error(message)