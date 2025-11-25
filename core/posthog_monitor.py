"""
PostHog Analytics - Event Tracking & Monitoring
Szczegółowy monitoring dla debug i observability
"""

import os
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path
from .logger import Logger

try:
    from posthog import Posthog
    HAS_POSTHOG = True
except ImportError:
    HAS_POSTHOG = False


class PostHogMonitor:
    """PostHog integration dla analytics i debug"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        logger: Optional['Logger'] = None,
        enabled: bool = True
    ):
        self.logger = logger or Logger("PostHogMonitor")
        self.enabled = enabled and HAS_POSTHOG

        # PostHog API key - from env or config
        self.api_key = api_key or os.getenv('POSTHOG_API_KEY')

        if self.enabled and self.api_key:
            try:
                Posthog.api_key = self.api_key
                Posthog.host = "https://us.posthog.com"
                self.ph = Posthog
                self.logger.info(f"PostHog initialized: {self.api_key[:10]}...")
            except Exception as e:
                self.logger.error("PostHog init failed", e)
                self.enabled = False
        else:
            self.ph = None
            if not self.api_key:
                self.logger.warning("PostHog API key not found - monitoring disabled")
            if not HAS_POSTHOG:
                self.logger.warning("PostHog not installed - monitoring disabled")

        # Event queue for local tracking
        self.events = []
        self.max_queue_size = 1000

    def track_download(
        self,
        url: str,
        output_path: str,
        event_type: str = "started",
        status: str = "pending",
        **kwargs
    ) -> None:
        """Track download event"""
        event = {
            'event': 'download',
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                'url': url,
                'url_domain': self._extract_domain(url),
                'output_path': str(output_path),
                'event_type': event_type,  # started, progress, completed, failed
                'status': status,
                **kwargs
            }
        }
        self._send_event(event)

    def track_progress(
        self,
        url: str,
        percent: float,
        speed: str = "N/A",
        eta: str = "N/A",
        **kwargs
    ) -> None:
        """Track download progress"""
        event = {
            'event': 'download_progress',
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                'url': url,
                'url_domain': self._extract_domain(url),
                'percent': percent,
                'speed': speed,
                'eta': eta,
                **kwargs
            }
        }
        self._send_event(event)

    def track_validation(
        self,
        url: str,
        validator_type: str,  # url, file, etc
        result: bool,
        reason: str = "OK",
        **kwargs
    ) -> None:
        """Track validation events"""
        event = {
            'event': 'validation',
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                'url': url,
                'validator_type': validator_type,
                'result': result,
                'reason': reason,
                **kwargs
            }
        }
        self._send_event(event)

    def track_error(
        self,
        error_type: str,
        message: str,
        url: str = "",
        context: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> None:
        """Track error events for debugging"""
        event = {
            'event': 'error',
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                'error_type': error_type,
                'message': message,
                'url': url,
                'context': context or {},
                **kwargs
            }
        }
        self._send_event(event)

    def track_system_metrics(
        self,
        cpu_percent: float,
        memory_percent: float,
        disk_percent: float,
        active_downloads: int = 0,
        **kwargs
    ) -> None:
        """Track system performance metrics"""
        event = {
            'event': 'system_metrics',
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory_percent,
                'disk_percent': disk_percent,
                'active_downloads': active_downloads,
                **kwargs
            }
        }
        self._send_event(event)

    def track_backup(
        self,
        backup_type: str,
        status: str,
        files_count: int = 0,
        size_bytes: int = 0,
        **kwargs
    ) -> None:
        """Track backup operations"""
        event = {
            'event': 'backup',
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                'backup_type': backup_type,
                'status': status,
                'files_count': files_count,
                'size_bytes': size_bytes,
                **kwargs
            }
        }
        self._send_event(event)

    def track_custom(
        self,
        event_name: str,
        properties: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> None:
        """Track custom event"""
        event = {
            'event': event_name,
            'timestamp': datetime.utcnow().isoformat(),
            'properties': {
                **(properties or {}),
                **kwargs
            }
        }
        self._send_event(event)

    def _send_event(self, event: Dict[str, Any]) -> None:
        """Send event to PostHog or local queue"""
        try:
            if self.enabled and self.ph:
                # Send to PostHog
                self.ph.capture(
                    distinct_id=self._get_user_id(),
                    event=event['event'],
                    properties=event['properties']
                )
            else:
                # Store in local queue for debugging
                self._queue_event(event)

            self.logger.debug(f"Event tracked: {event['event']}")

        except Exception as e:
            self.logger.error(f"Failed to track event: {event['event']}", e)
            self._queue_event(event)  # Fallback to local queue

    def _queue_event(self, event: Dict[str, Any]) -> None:
        """Queue event locally"""
        if len(self.events) < self.max_queue_size:
            self.events.append(event)
        else:
            # Remove oldest event if queue is full
            self.events.pop(0)
            self.events.append(event)

    def get_events(self, limit: int = 100) -> list:
        """Get tracked events (for debugging)"""
        return list(reversed(self.events[-limit:]))

    def export_events(self, filepath: Path) -> bool:
        """Export events to JSON file"""
        try:
            import json
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)

            with open(filepath, 'w') as f:
                json.dump(self.events, f, indent=2)

            self.logger.info(f"Events exported: {filepath}")
            return True
        except Exception as e:
            self.logger.error(f"Export failed: {filepath}", e)
            return False

    def get_summary(self) -> Dict[str, Any]:
        """Get analytics summary"""
        events_by_type = {}
        errors_count = 0
        downloads_count = 0

        for event in self.events:
            event_type = event.get('event')
            events_by_type[event_type] = events_by_type.get(event_type, 0) + 1

            if event_type == 'error':
                errors_count += 1
            elif event_type == 'download' and event.get('properties', {}).get('event_type') == 'completed':
                downloads_count += 1

        return {
            'total_events': len(self.events),
            'events_by_type': events_by_type,
            'errors_count': errors_count,
            'downloads_count': downloads_count,
            'enabled': self.enabled
        }

    def flush(self) -> None:
        """Flush events to PostHog"""
        try:
            if self.enabled and self.ph:
                self.ph.flush()
                self.logger.info("Events flushed to PostHog")
        except Exception as e:
            self.logger.error("Flush failed", e)

    @staticmethod
    def _extract_domain(url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse
            return urlparse(url).netloc
        except:
            return "unknown"

    @staticmethod
    def _get_user_id() -> str:
        """Get unique user ID"""
        import socket
        import hashlib
        try:
            hostname = socket.gethostname()
            return hashlib.md5(hostname.encode()).hexdigest()[:12]
        except:
            return "anonymous"

    def __enter__(self):
        """Context manager support"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Flush on exit"""
        self.flush()
