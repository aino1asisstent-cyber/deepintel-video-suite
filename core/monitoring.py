"""
Comprehensive Monitoring - Combines Logger + PostHog
All logs automatically tracked for debug visibility
"""

import threading
from typing import Optional, Dict, Any
from pathlib import Path
from .logger import Logger
from .posthog_monitor import PostHogMonitor


class ComprehensiveMonitor:
    """Main monitoring service - Log tracking + Analytics"""

    def __init__(
        self,
        config_dir: Optional[Path] = None,
        posthog_api_key: Optional[str] = None,
        debug_mode: bool = False
    ):
        self.config_dir = config_dir or Path.home() / ".video_downloader"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.debug_mode = debug_mode

        # Core logger
        self.logger = Logger("Monitoring", self.config_dir / "logs")

        # PostHog analytics
        self.posthog = PostHogMonitor(
            api_key=posthog_api_key,
            logger=self.logger,
            enabled=True
        )

        # Monitoring state
        self.start_time = None
        self.stop_time = None
        self.lock = threading.Lock()

        self.logger.info("ComprehensiveMonitor initialized")

    def monitor_download(
        self,
        url: str,
        output_path: str,
        event_type: str = "started"
    ) -> None:
        """Monitor download with full tracking"""
        self.logger.info(f"[DOWNLOAD] {event_type}: {url}")
        self.posthog.track_download(
            url=url,
            output_path=output_path,
            event_type=event_type
        )

    def monitor_download_progress(
        self,
        url: str,
        percent: float,
        speed: str = "N/A",
        eta: str = "N/A"
    ) -> None:
        """Monitor download progress"""
        self.logger.debug(f"[PROGRESS] {url}: {percent}% ({speed}) ETA: {eta}")
        self.posthog.track_progress(
            url=url,
            percent=percent,
            speed=speed,
            eta=eta
        )

    def monitor_validation(
        self,
        url: str,
        validator_type: str,
        result: bool,
        reason: str = "OK"
    ) -> None:
        """Monitor validation result"""
        status = "PASS" if result else "FAIL"
        self.logger.info(f"[VALIDATION] {validator_type}: {status} - {reason}")
        self.posthog.track_validation(
            url=url,
            validator_type=validator_type,
            result=result,
            reason=reason
        )

    def monitor_error(
        self,
        error_type: str,
        message: str,
        url: str = "",
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """Monitor error with full context"""
        self.logger.error(f"[ERROR] {error_type}: {message}", context)
        self.posthog.track_error(
            error_type=error_type,
            message=message,
            url=url,
            context=context
        )

    def monitor_system_metrics(
        self,
        cpu_percent: float,
        memory_percent: float,
        disk_percent: float,
        active_downloads: int = 0
    ) -> None:
        """Monitor system performance"""
        if self.debug_mode:
            self.logger.debug(
                f"[SYSTEM] CPU: {cpu_percent}% | MEM: {memory_percent}% | DISK: {disk_percent}% | Downloads: {active_downloads}"
            )
        self.posthog.track_system_metrics(
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            disk_percent=disk_percent,
            active_downloads=active_downloads
        )

    def monitor_backup(
        self,
        backup_type: str,
        status: str,
        files_count: int = 0,
        size_bytes: int = 0
    ) -> None:
        """Monitor backup operation"""
        self.logger.info(f"[BACKUP] {backup_type}: {status} ({files_count} files, {size_bytes} bytes)")
        self.posthog.track_backup(
            backup_type=backup_type,
            status=status,
            files_count=files_count,
            size_bytes=size_bytes
        )

    def get_debug_info(self) -> Dict[str, Any]:
        """Get comprehensive debug information"""
        return {
            'events_summary': self.posthog.get_summary(),
            'recent_events': self.posthog.get_events(limit=50),
            'debug_mode': self.debug_mode,
            'posthog_enabled': self.posthog.enabled
        }

    def export_debug_logs(self, filepath: Optional[Path] = None) -> bool:
        """Export all logs for debugging"""
        filepath = filepath or self.config_dir / "debug_export.json"
        return self.posthog.export_events(filepath)

    def enable_debug_mode(self) -> None:
        """Enable verbose debug logging"""
        self.debug_mode = True
        self.logger.info("Debug mode enabled - verbose logging active")

    def disable_debug_mode(self) -> None:
        """Disable verbose debug logging"""
        self.debug_mode = False
        self.logger.info("Debug mode disabled")

    def flush(self) -> None:
        """Flush all events"""
        self.posthog.flush()
        self.logger.info("Monitoring flushed")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.flush()
