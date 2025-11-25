"""
Logger - Unified Logging Service
"""

import logging
from pathlib import Path
from typing import Optional
from .interfaces import ILogger


class Logger(ILogger):
    """Centralizowane logowanie"""

    def __init__(self, name: str = "VideoDownloader", log_dir: Optional[Path] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)

        # File handler
        if log_dir is None:
            log_dir = Path.home() / ".video_downloader" / "logs"

        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f"{name}.log"

        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s - %(message)s'
        )
        file_handler.setFormatter(file_format)
        self.logger.addHandler(file_handler)

    def info(self, message: str) -> None:
        """Loguj informację"""
        self.logger.info(message)

    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Loguj błąd"""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message)

    def debug(self, message: str) -> None:
        """Loguj debug"""
        self.logger.debug(message)

    def warning(self, message: str) -> None:
        """Loguj ostrzeżenie"""
        self.logger.warning(message)
