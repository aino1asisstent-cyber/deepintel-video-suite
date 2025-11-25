"""
📝 STRUCTURED LOGGING - Single Responsibility: JSON format logs
"""

import json
import logging
from datetime import datetime
from typing import Any, Dict


class StructuredLogger:
    """JSON-formatted logging for production"""

    def __init__(self, name: str, log_file: str = None):
        self.name = name
        self.logger = logging.getLogger(name)

        # Console handler
        console_handler = logging.StreamHandler()
        formatter = logging.Formatter('%(message)s')
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File handler (if specified)
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

        self.logger.setLevel(logging.DEBUG)

    def _log(self, level: str, event: str, **kwargs) -> None:
        """Internal logging with structured format"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "service": self.name,
            "event": event,
            **kwargs
        }
        self.logger.info(json.dumps(log_entry))

    def debug(self, event: str, **kwargs) -> None:
        self._log("DEBUG", event, **kwargs)

    def info(self, event: str, **kwargs) -> None:
        self._log("INFO", event, **kwargs)

    def warning(self, event: str, **kwargs) -> None:
        self._log("WARNING", event, **kwargs)

    def error(self, event: str, exception: Exception = None, **kwargs) -> None:
        if exception:
            kwargs['exception'] = str(exception)
        self._log("ERROR", event, **kwargs)
