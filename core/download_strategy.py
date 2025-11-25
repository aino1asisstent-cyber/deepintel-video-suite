"""
Download Strategy - Intelligently selects best downloader for URL
Uses yt_dlp for video platforms, requests for generic files
"""

from pathlib import Path
from typing import Optional
from .logger import Logger
from .download import Downloader
from .yt_downloader import YTDLPDownloader


class DownloadStrategy:
    """Strategy pattern - select best downloader based on URL"""

    def __init__(self, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("DownloadStrategy")
        self.generic_downloader = Downloader(logger=self.logger)
        self.yt_downloader = YTDLPDownloader(logger=self.logger)

    def get_downloader(self, url: str):
        """Select appropriate downloader for URL"""
        if YTDLPDownloader.supports_url(url):
            self.logger.debug(f"Using YTDLPDownloader for: {url}")
            return self.yt_downloader
        else:
            self.logger.debug(f"Using generic Downloader for: {url}")
            return self.generic_downloader

    def download(self, url: str, output_path: Path) -> bool:
        """Download with intelligent strategy"""
        downloader = self.get_downloader(url)
        return downloader.download(url, output_path)

    def add_to_queue(self, url: str, priority: int = 0) -> bool:
        """Queue download with strategy"""
        downloader = self.get_downloader(url)
        return downloader.add_to_queue(url, priority)

    def get_queue_status(self) -> dict:
        """Get combined queue status"""
        return {
            'generic_queue': self.generic_downloader.get_queue_status(),
            'yt_queue': self.yt_downloader.get_queue_status(),
        }

    def add_callback(self, event: str, callback) -> None:
        """Add callbacks to both downloaders"""
        self.generic_downloader.add_callback(event, callback)
        self.yt_downloader.add_callback(event, callback)
