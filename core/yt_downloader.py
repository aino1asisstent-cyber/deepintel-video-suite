"""
YouTube/Vimeo Downloader using yt_dlp
Specialized handler for video platforms
"""

import threading
from pathlib import Path
from typing import Callable, Optional
from .interfaces import IDownloader
from .logger import Logger

try:
    import yt_dlp
    HAS_YT_DLP = True
except ImportError:
    HAS_YT_DLP = False


class YTDLPDownloader(IDownloader):
    """yt_dlp-based downloader for YouTube, Vimeo, Twitch, etc."""

    def __init__(self, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("YTDLPDownloader")
        if not HAS_YT_DLP:
            self.logger.warning("yt_dlp not installed - fallback to requests required")

        self.queue = []
        self.completed = []
        self.failed = []
        self.active_downloads = 0
        self.callbacks = {
            'queued': [], 'start': [], 'progress': [],
            'complete': [], 'error': []
        }

    def download(self, url: str, output_path: Path) -> bool:
        """Download video using yt_dlp"""
        if not HAS_YT_DLP:
            self.logger.error("yt_dlp not installed")
            self._trigger('error', url, "yt_dlp not installed")
            return False

        try:
            output_path = Path(output_path)
            output_path.mkdir(parents=True, exist_ok=True)

            def progress_hook(d):
                """Progress callback from yt_dlp"""
                if d['status'] == 'downloading':
                    try:
                        percent_str = d.get('_percent_str', '0%').replace('%', '').strip()
                        percent = float(percent_str) if percent_str else 0
                        speed = d.get('_speed_str', 'N/A')
                        eta = d.get('_eta_str', 'N/A')
                        self._trigger('progress', url, percent, speed, eta)
                    except Exception as e:
                        self.logger.debug(f"Progress hook error: {e}")
                elif d['status'] == 'finished':
                    self._trigger('progress', url, 100, "Download complete", "0s")

            ydl_opts = {
                'format': 'best[height<=1080]/best',
                'outtmpl': str(output_path / '%(title)s.%(ext)s'),
                'progress_hooks': [progress_hook],
                'quiet': True,
                'no_warnings': True,
                'merge_output_format': 'mp4',
                'socket_timeout': 300,
                'retries': 3,
            }

            self._trigger('start', url)

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                try:
                    # Extract info first to get metadata
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', 'video')
                    filename = ydl.prepare_filename(info)

                    # Download in thread
                    def _download():
                        try:
                            ydl.download([url])
                            self.completed.append((url, Path(filename)))
                            self._trigger('complete', url, Path(filename), title)
                            self.logger.info(f"Downloaded: {title}")
                        except Exception as e:
                            self._trigger('error', url, str(e))
                            self.failed.append((url, str(e)))
                            self.logger.error(f"Download error: {url}", e)

                    thread = threading.Thread(target=_download, daemon=True)
                    thread.start()
                    thread.join(timeout=3600)  # 1 hour timeout

                    return True

                except Exception as e:
                    self.logger.error(f"Extract info failed: {url}", e)
                    self._trigger('error', url, str(e))
                    self.failed.append((url, str(e)))
                    return False

        except Exception as e:
            self.logger.error(f"YTDLPDownloader failed: {url}", e)
            self._trigger('error', url, str(e))
            self.failed.append((url, str(e)))
            return False

    def add_to_queue(self, url: str, priority: int = 0) -> bool:
        """Queue URL for download"""
        self.queue.append({'url': url, 'priority': priority})
        self._trigger('queued', url)
        return True

    def get_queue_status(self) -> dict:
        """Get download queue status"""
        return {
            'queue_size': len(self.queue),
            'active': self.active_downloads,
            'completed': len(self.completed),
            'failed': len(self.failed)
        }

    def add_callback(self, event: str, callback: Callable) -> None:
        """Add event callback"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)

    def _trigger(self, event: str, *args, **kwargs) -> None:
        """Trigger event callbacks"""
        for callback in self.callbacks.get(event, []):
            try:
                callback(*args, **kwargs)
            except Exception as e:
                self.logger.error(f"Callback error: {event}", e)

    @staticmethod
    def supports_url(url: str) -> bool:
        """Check if URL is supported by yt_dlp"""
        supported_domains = [
            'youtube.com', 'youtu.be', 'youtube-nocookie.com',
            'vimeo.com', 'twitch.tv', 'dailymotion.com',
            'twitter.com', 'x.com', 'instagram.com'
        ]
        url_lower = url.lower()
        return any(domain in url_lower for domain in supported_domains)
