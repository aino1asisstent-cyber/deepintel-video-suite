"""
Application Container - Integracja wszystkich serwisów
"""

import os
from pathlib import Path
from typing import Optional
from .logger import Logger
from .download_strategy import DownloadStrategy
from .validator import UrlValidator, FileValidator
from .monitor import SystemMonitor, DownloadMonitor
from .backup import BackupService
from .monitoring import ComprehensiveMonitor
from .gdpr import GDPRCompliance


class Application:
    """Główny kontener aplikacji - SOLID Architecture + Monitoring"""

    def __init__(
        self,
        config_dir: Optional[Path] = None,
        posthog_api_key: Optional[str] = None,
        debug_mode: bool = False
    ):
        self.config_dir = config_dir or Path.home() / ".video_downloader"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.debug_mode = debug_mode

        # Logger - centralizowany dla wszystkich serwisów
        self.logger = Logger("VideoDownloader", self.config_dir / "logs")

        # Comprehensive Monitoring (Logger + PostHog)
        posthog_key = posthog_api_key or os.getenv('POSTHOG_API_KEY')
        self.monitoring = ComprehensiveMonitor(
            config_dir=self.config_dir,
            posthog_api_key=posthog_key,
            debug_mode=debug_mode
        )

        # Validators - rozdzielona odpowiedzialność
        self.url_validator = UrlValidator(self.logger)
        self.file_validator = FileValidator(self.logger)

        # Downloader - Strategy pattern (YTDLPDownloader + generic Downloader)
        self.downloader = DownloadStrategy(logger=self.logger)

        # Monitors - czyste monitory
        self.system_monitor = SystemMonitor(self.logger)
        self.download_monitor = DownloadMonitor(self.logger)

        # GDPR Compliance
        self.gdpr = GDPRCompliance(self.config_dir, self.logger)

        # Backup Service
        self.backup_service = BackupService(
            self.config_dir / "backups",
            self.logger
        )

        # Chat & File Management (NEW)
        from .chat_monitor import ChatMonitor
        from .file_manager import FileManager
        from .background_worker import BackgroundWorker
        from .chat_parser import ChatParser
        from .video_metadata import VideoMetadata
        from .json_archiver import JsonArchiver
        
        self.chat_monitor = ChatMonitor(self.logger)
        self.file_manager = FileManager(
            download_dir=self.config_dir / "downloads",
            logger=self.logger
        )
        self.background = BackgroundWorker(self.logger)
        self.chat_parser = ChatParser()
        self.video_metadata = VideoMetadata()
        self.archiver = JsonArchiver(
            archive_dir=self.config_dir / "archives",
            logger=self.logger
        )
        self._setup_background_tasks()

        self.logger.info("Application initialized with monitoring")
        self.monitoring.logger.info("Application started - monitoring active")

    def _setup_background_tasks(self) -> None:
        """Setup background monitoring tasks"""
        self.background.add_task(
            'chat_monitor',
            self._monitor_chats_task,
            interval=60
        )
        self.background.add_task(
            'cleanup_files',
            lambda: self.file_manager.cleanup_old_files(days=7),
            interval=3600
        )

    def _monitor_chats_task(self) -> None:
        """
        Background task: Complete chat monitoring PIPELINE
        
        Flow:
        1. ChatMonitor: Scan all chats (GPT, Grok, Telegram, Discord, WhatsApp)
        2. ChatParser: Parse messages, extract code, links, metadata
        3. JsonArchiver: Archive to JSON files
        4. VideoMetadata: Extract video info
        5. Search/Stats: Available for user
        """
        try:
            # STAGE 1: MONITOR - Scan all chats
            links = self.chat_monitor.scan_all_chats()
            if not links:
                return
            
            self.logger.info(f"PIPELINE START: Found {len(links)} chats to process")
            
            # STAGE 2: PARSE - For each chat found, parse it
            for link_info in links:
                chat_type = link_info.get('source', 'unknown')
                chat_title = link_info.get('title', 'Untitled Chat')
                chat_messages = link_info.get('messages', [])
                
                # Skip empty chats
                if not chat_messages:
                    continue
                
                # Parse with ChatParser
                parsed_history = self.chat_parser.parse_chat_history(
                    chat_messages,
                    chat_title=chat_title
                )
                
                self.logger.info(f"PARSED: {chat_type}/{chat_title} - {parsed_history['metadata']['message_count']} messages")
                
                # STAGE 3: ARCHIVE - Save to JSON
                archive_path = self.archiver.archive_chat(parsed_history, chat_type=chat_type)
                if archive_path:
                    self.logger.info(f"ARCHIVED: {archive_path.name}")
                
                # STAGE 4: EXTRACT VIDEO METADATA - If video links found
                for link in parsed_history.get('links', []):
                    if link.get('type') == 'video':
                        video_url = link.get('url')
                        if not video_url:
                            continue
                        # Create temporary path for metadata
                        from pathlib import Path
                        temp_path = self.config_dir / "temp" / "video_meta"
                        temp_path.mkdir(parents=True, exist_ok=True)
                        video_meta = self.video_metadata.parse_video(
                            url=video_url,
                            title=f"Video from {chat_title}",
                            filepath=temp_path / "metadata.json",
                            source_chat=f"{chat_type}/{chat_title}"
                        )
                        video_archive = self.archiver.archive_video_metadata(video_meta)
                        if video_archive:
                            self.logger.info(f"VIDEO METADATA ARCHIVED: {video_archive.name}")
            
            # STAGE 5: STATS - Update statistics
            stats = self.archiver.get_statistics()
            self.logger.info(f"PIPELINE COMPLETE: {stats['total_files']} total archived files, {stats['total_size_mb']:.2f}MB")
            
        except Exception as e:
            self.logger.error('Chat pipeline failed', exception=e)

    def start(self) -> None:
        """Uruchom aplikację"""
        self.logger.info("Starting application")
        self.system_monitor.start()
        self.download_monitor.start()
        self.background.start()

    def stop(self) -> None:
        """Zatrzymaj aplikację"""
        self.logger.info("Stopping application")
        self.system_monitor.stop()
        self.download_monitor.stop()
        self.background.stop()

    def download_with_fallback(self, url: str, output_dir: Optional[str] = None) -> bool:
        """
        Download URL with automatic file handling
        
        - Detects ZIP files and extracts them
        - Handles 404 with fallback
        - Manages temporary files
        """
        try:
            # Try direct download
            filepath = self.file_manager.download_file(url)
            if not filepath:
                # Try 404 fallback strategies
                filepath = self.file_manager.handle_404(url)
            
            if not filepath:
                self.logger.error(f'Download failed: {url}')
                return False
            
            # Auto-extract ZIP if needed
            if filepath.suffix.lower() == '.zip':
                extracted = self.file_manager.extract_zip(filepath)
                self.logger.info(f'ZIP extracted: {extracted}')
            
            return True
        except Exception as e:
            self.logger.error('Download with fallback failed', exception=e)
            return False

    def get_status(self) -> dict:
        """Pobierz status aplikacji"""
        return {
            'system': self.system_monitor.get_stats(),
            'downloads': self.download_monitor.get_stats(),
            'queue': self.downloader.get_queue_status()
        }
