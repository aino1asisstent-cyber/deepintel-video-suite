"""
Downloader - Pure Download Logic
"""

import requests
import threading
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple
from urllib.parse import unquote, urlparse
from collections import deque
from .interfaces import IDownloader
from .logger import Logger
from .validator import UrlValidator, FileValidator


class Downloader(IDownloader):
    """Obsługa pobierania - odpowiedzialność #1"""

    def __init__(self, max_concurrent: int = 3, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("Downloader")
        self.url_validator = UrlValidator(self.logger)
        self.file_validator = FileValidator(self.logger)

        self.queue = deque()
        self.completed = deque()
        self.failed = deque()

        self.max_concurrent = max_concurrent
        self.active_downloads = 0
        self.lock = threading.Lock()

        self.callbacks: Dict[str, list] = {
            'queued': [], 'start': [], 'progress': [],
            'complete': [], 'error': []
        }

    def download(self, url: str, output_path: Path) -> bool:
        """Pobierz plik synchronicznie"""
        try:
            valid, message = self.url_validator.validate(url)
            if not valid:
                self.logger.error(f"Invalid URL: {message}")
                return False

            filename = self._get_filename(url)
            filepath = Path(output_path) / filename

            self._trigger('start', url)

            response = requests.get(url, stream=True, timeout=300)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size:
                            progress = (downloaded / total_size) * 100
                            self._trigger('progress', url, progress, downloaded)

            # Waliduj pobrany plik
            valid, message = self.file_validator.validate(filepath)
            if not valid:
                filepath.unlink()
                self._trigger('error', url, f"Validation failed: {message}")
                return False

            self._trigger('complete', url, filepath, total_size)
            self.completed.append((url, filepath))
            self.logger.info(f"Downloaded: {filename}")
            return True

        except Exception as e:
            self.logger.error(f"Download failed: {url}", e)
            self._trigger('error', url, str(e))
            self.failed.append((url, str(e)))
            return False

    def add_to_queue(self, url: str, priority: int = 0) -> bool:
        """Dodaj URL do kolejki"""
        valid, message = self.url_validator.validate(url)
        if not valid:
            self.logger.warning(f"Invalid URL: {message}")
            return False

        with self.lock:
            self.queue.append({'url': url, 'priority': priority})
            self._trigger('queued', url)
            self.logger.debug(f"Queued: {url}")
        return True

    def get_queue_status(self) -> Dict:
        """Pobierz status kolejki"""
        with self.lock:
            return {
                'queue_size': len(self.queue),
                'active': self.active_downloads,
                'completed': len(self.completed),
                'failed': len(self.failed)
            }

    def add_callback(self, event: str, callback: Callable) -> None:
        """Dodaj callback dla zdarzenia"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)

    def _trigger(self, event: str, *args, **kwargs) -> None:
        """Wywoła callbacki dla zdarzenia"""
        for callback in self.callbacks.get(event, []):
            try:
                callback(*args, **kwargs)
            except Exception as e:
                self.logger.error(f"Callback error: {event}", e)

    def _get_filename(self, url: str) -> str:
        """Wyodrębnij nazwę pliku z URL"""
        try:
            parsed = urlparse(url)
            filename = parsed.path.split('/')[-1]

            if filename:
                filename = unquote(filename)
                # Usuń niebezpieczne znaki
                filename = "".join(c for c in filename if c.isalnum() or c in '.-_')

            return filename or 'download.mp4'
        except:
            return 'download.mp4'
