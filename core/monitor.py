"""
Monitors - Separated Monitoring Responsibilities
"""

import psutil
import time
import threading
from typing import Dict, Optional
from collections import deque
from .interfaces import IMonitor
from .logger import Logger


class SystemMonitor(IMonitor):
    """Monitor systemu - odpowiedzialność #1"""

    def __init__(self, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("SystemMonitor")
        self.monitoring = False

        self.stats = {
            'cpu': deque(maxlen=60),
            'memory': deque(maxlen=60),
            'disk': deque(maxlen=60)
        }

        self.monitor_thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Rozpocznij monitoring"""
        if self.monitoring:
            return

        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        self.logger.info("System monitoring started")

    def stop(self) -> None:
        """Zatrzymaj monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        self.logger.info("System monitoring stopped")

    def get_stats(self) -> Dict:
        """Pobierz statystyki"""
        return {
            'cpu': list(self.stats['cpu']),
            'memory': list(self.stats['memory']),
            'disk': list(self.stats['disk']),
            'cpu_avg': sum(self.stats['cpu']) / len(self.stats['cpu']) if self.stats['cpu'] else 0,
            'memory_avg': sum(self.stats['memory']) / len(self.stats['memory']) if self.stats['memory'] else 0
        }

    def _monitor_loop(self) -> None:
        """Pętla monitorowania"""
        while self.monitoring:
            try:
                self.stats['cpu'].append(psutil.cpu_percent(interval=1))
                self.stats['memory'].append(psutil.virtual_memory().percent)
                self.stats['disk'].append(psutil.disk_usage('/').percent)
                time.sleep(5)
            except Exception as e:
                self.logger.error("Monitor loop error", e)


class DownloadMonitor(IMonitor):
    """Monitor pobierania - odpowiedzialność #2"""

    def __init__(self, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("DownloadMonitor")
        self.monitoring = False

        self.stats = {
            'total_downloads': 0,
            'successful': 0,
            'failed': 0,
            'total_size': 0,
            'total_time': 0,
            'average_speed': 0
        }

        self.current_downloads = {}

    def start(self) -> None:
        """Rozpocznij monitoring"""
        self.monitoring = True
        self.logger.info("Download monitoring started")

    def stop(self) -> None:
        """Zatrzymaj monitoring"""
        self.monitoring = False
        self.logger.info("Download monitoring stopped")

    def get_stats(self) -> Dict:
        """Pobierz statystyki"""
        return self.stats.copy()

    def log_download_start(self, url: str) -> None:
        """Zaloguj początek pobierania"""
        self.current_downloads[url] = {
            'start_time': time.time(),
            'bytes': 0
        }

    def log_download_complete(self, url: str, size: int, success: bool) -> None:
        """Zaloguj zakończenie pobierania"""
        if url not in self.current_downloads:
            return

        start_time = self.current_downloads[url]['start_time']
        elapsed = time.time() - start_time

        self.stats['total_downloads'] += 1
        self.stats['total_size'] += size
        self.stats['total_time'] += elapsed

        if success:
            self.stats['successful'] += 1
        else:
            self.stats['failed'] += 1

        if self.stats['total_time'] > 0:
            self.stats['average_speed'] = self.stats['total_size'] / self.stats['total_time']

        del self.current_downloads[url]
        self.logger.debug(f"Download logged: {url} ({size} bytes, {elapsed:.1f}s)")
