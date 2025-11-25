"""
Stability Tests - Badanie stabilności Core Architecture
"""

import unittest
import tempfile
from pathlib import Path
from core.logger import Logger
from core.validator import UrlValidator, FileValidator
from core.download import Downloader
from core.monitor import SystemMonitor, DownloadMonitor
from core.backup import BackupService
from core.app import Application


class TestCoreStability(unittest.TestCase):
    """Test stabilności nowej architektury"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.logger = Logger("TestCore", self.temp_dir)

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_logger_stability(self):
        """Test stabilności Logger"""
        self.logger.info("Test message")
        self.logger.debug("Debug message")
        self.logger.warning("Warning message")
        self.logger.error("Error message")
        self.assertTrue(True)

    def test_url_validator_stability(self):
        """Test stabilności URL Validator"""
        validator = UrlValidator(self.logger)

        # Testy pozytywne
        valid, msg = validator.validate("https://youtube.com/watch?v=test")
        self.assertTrue(valid, "YouTube URL should be valid")

        valid, msg = validator.validate("https://example.com/video.mp4")
        self.assertTrue(valid, "Video URL should be valid")

        # Testy negatywne
        valid, msg = validator.validate("javascript:alert('xss')")
        self.assertFalse(valid, "JavaScript URL should be invalid")

        valid, msg = validator.validate("ftp://example.com/file")
        self.assertFalse(valid, "FTP URL should be invalid")

    def test_file_validator_stability(self):
        """Test stabilności File Validator"""
        validator = FileValidator(self.logger)

        # Utwórz test file
        test_file = self.temp_dir / "test.mp4"
        test_file.write_bytes(b'\x00\x00\x00\x18ftypmp4' + b'test' * 100)

        valid, msg = validator.validate(test_file)
        self.assertTrue(valid, "Valid MP4 file should pass")

        # Test nieistniejącego pliku
        fake_file = self.temp_dir / "nonexistent.mp4"
        valid, msg = validator.validate(fake_file)
        self.assertFalse(valid, "Nonexistent file should fail")

    def test_downloader_stability(self):
        """Test stabilności Downloader"""
        downloader = Downloader(logger=self.logger)

        # Test Queue
        result = downloader.add_to_queue("https://example.com/test.mp4")
        self.assertTrue(result, "Should add valid URL to queue")

        status = downloader.get_queue_status()
        self.assertEqual(status['queue_size'], 1, "Queue size should be 1")

        # Test invalid URL
        result = downloader.add_to_queue("javascript:alert('xss')")
        self.assertFalse(result, "Invalid URL should not be queued")

    def test_system_monitor_stability(self):
        """Test stabilności System Monitor"""
        monitor = SystemMonitor(self.logger)

        monitor.start()
        self.assertTrue(monitor.monitoring, "Monitor should be running")

        stats = monitor.get_stats()
        self.assertIn('cpu', stats, "Stats should have cpu")
        self.assertIn('memory', stats, "Stats should have memory")

        monitor.stop()
        self.assertFalse(monitor.monitoring, "Monitor should be stopped")

    def test_download_monitor_stability(self):
        """Test stabilności Download Monitor"""
        monitor = DownloadMonitor(self.logger)

        monitor.start()
        monitor.log_download_start("https://example.com/test.mp4")
        monitor.log_download_complete("https://example.com/test.mp4", 1024*1024, True)

        stats = monitor.get_stats()
        self.assertEqual(stats['total_downloads'], 1, "Should have 1 download")
        self.assertEqual(stats['successful'], 1, "Should have 1 successful")

        monitor.stop()

    def test_backup_service_stability(self):
        """Test stabilności Backup Service"""
        backup_dir = self.temp_dir / "backups"
        service = BackupService(backup_dir, self.logger)

        backups = service.list_backups()
        self.assertEqual(len(backups), 0, "Should have no backups initially")

    def test_application_container_stability(self):
        """Test stabilności Application Container"""
        app = Application(self.temp_dir)

        app.start()
        status = app.get_status()

        self.assertIn('system', status, "Status should have system")
        self.assertIn('downloads', status, "Status should have downloads")
        self.assertIn('queue', status, "Status should have queue")

        app.stop()

    def test_single_responsibility(self):
        """Test Single Responsibility Principle"""
        # Logger - do logowania
        logger = Logger("Test", self.temp_dir)
        self.assertIsNotNone(logger)

        # Validators - do walidacji
        url_val = UrlValidator(logger)
        file_val = FileValidator(logger)
        self.assertIsNotNone(url_val)
        self.assertIsNotNone(file_val)

        # Downloader - do pobierania
        downloader = Downloader(logger=logger)
        self.assertIsNotNone(downloader)

        # Monitors - do monitorowania
        sys_mon = SystemMonitor(logger)
        dl_mon = DownloadMonitor(logger)
        self.assertIsNotNone(sys_mon)
        self.assertIsNotNone(dl_mon)

        # Backup - do backupów
        backup = BackupService(self.temp_dir / "backups", logger)
        self.assertIsNotNone(backup)


if __name__ == '__main__':
    unittest.main()

class TestYTDLPIntegration(unittest.TestCase):
    """Testy YTDLPDownloader integracji"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.logger = Logger("TestYTDLP", self.temp_dir)

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_yt_downloader_stability(self):
        """Test YTDLPDownloader stability"""
        from core.yt_downloader import YTDLPDownloader
        downloader = YTDLPDownloader(self.logger)
        self.assertIsNotNone(downloader)

    def test_yt_supports_url(self):
        """Test YouTube URL detection"""
        from core.yt_downloader import YTDLPDownloader
        
        youtube_urls = [
            "https://www.youtube.com/watch?v=test",
            "https://youtu.be/test",
            "https://vimeo.com/123456"
        ]
        
        for url in youtube_urls:
            result = YTDLPDownloader.supports_url(url)
            self.assertTrue(result, f"Should support {url}")

    def test_yt_not_supports_generic(self):
        """Test generic URL detection"""
        from core.yt_downloader import YTDLPDownloader
        
        generic_urls = [
            "https://example.com/video.mp4",
            "https://mysite.com/file.zip"
        ]
        
        for url in generic_urls:
            result = YTDLPDownloader.supports_url(url)
            self.assertFalse(result, f"Should not support {url}")

    def test_download_strategy_selection(self):
        """Test DownloadStrategy URL selection"""
        from core.download_strategy import DownloadStrategy
        
        strategy = DownloadStrategy(self.logger)
        
        # YouTube should use YTDLPDownloader
        yt_downloader = strategy.get_downloader("https://youtube.com/watch?v=test")
        from core.yt_downloader import YTDLPDownloader
        self.assertIsInstance(yt_downloader, YTDLPDownloader)
        
        # Generic should use Downloader
        generic_downloader = strategy.get_downloader("https://example.com/test.mp4")
        from core.download import Downloader
        self.assertIsInstance(generic_downloader, Downloader)

    def test_strategy_callbacks(self):
        """Test DownloadStrategy callbacks"""
        from core.download_strategy import DownloadStrategy
        
        strategy = DownloadStrategy(self.logger)
        
        callbacks_called = []
        def test_callback(*args):
            callbacks_called.append(args)
        
        strategy.add_callback('queued', test_callback)
        strategy.add_to_queue("https://example.com/test.mp4")
        
        # Callback should be called
        self.assertTrue(len(callbacks_called) >= 1)


class TestMonitoring(unittest.TestCase):
    """Testy PostHog monitoring"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.logger = Logger("TestMonitoring", self.temp_dir)

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_posthog_monitor_init(self):
        """Test PostHogMonitor initialization"""
        from core.posthog_monitor import PostHogMonitor
        
        monitor = PostHogMonitor(logger=self.logger, enabled=True)
        self.assertIsNotNone(monitor)
        self.assertTrue(isinstance(monitor.events, list))

    def test_track_download_event(self):
        """Test download event tracking"""
        from core.posthog_monitor import PostHogMonitor
        
        monitor = PostHogMonitor(logger=self.logger)
        monitor.track_download(
            url="https://youtube.com/watch?v=test",
            output_path="/tmp/video.mp4",
            event_type="started"
        )
        
        # Event should be queued
        self.assertTrue(len(monitor.events) > 0)
        event = monitor.events[0]
        self.assertEqual(event['event'], 'download')

    def test_track_error_event(self):
        """Test error event tracking"""
        from core.posthog_monitor import PostHogMonitor
        
        monitor = PostHogMonitor(logger=self.logger)
        monitor.track_error(
            error_type="validation_failed",
            message="Invalid URL format",
            url="https://invalid-url"
        )
        
        self.assertTrue(len(monitor.events) > 0)
        event = monitor.events[0]
        self.assertEqual(event['event'], 'error')

    def test_comprehensive_monitor(self):
        """Test ComprehensiveMonitor"""
        from core.monitoring import ComprehensiveMonitor
        
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir)
        self.assertIsNotNone(monitor.posthog)
        self.assertIsNotNone(monitor.logger)

    def test_monitor_download(self):
        """Test ComprehensiveMonitor.monitor_download"""
        from core.monitoring import ComprehensiveMonitor
        
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir)
        monitor.monitor_download(
            url="https://youtube.com/watch?v=test",
            output_path="/tmp",
            event_type="started"
        )
        
        # Events should be tracked
        summary = monitor.get_debug_info()
        self.assertTrue(summary['events_summary']['total_events'] > 0)

    def test_monitor_validation(self):
        """Test ComprehensiveMonitor.monitor_validation"""
        from core.monitoring import ComprehensiveMonitor
        
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir)
        monitor.monitor_validation(
            url="https://youtube.com/watch?v=test",
            validator_type="url",
            result=True,
            reason="OK"
        )
        
        summary = monitor.get_debug_info()
        self.assertTrue(summary['events_summary']['total_events'] > 0)

    def test_debug_mode(self):
        """Test debug mode"""
        from core.monitoring import ComprehensiveMonitor
        
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir, debug_mode=False)
        self.assertFalse(monitor.debug_mode)
        
        monitor.enable_debug_mode()
        self.assertTrue(monitor.debug_mode)
        
        monitor.disable_debug_mode()
        self.assertFalse(monitor.debug_mode)

    def test_get_summary(self):
        """Test analytics summary"""
        from core.posthog_monitor import PostHogMonitor
        
        monitor = PostHogMonitor(logger=self.logger)
        
        # Track some events
        monitor.track_download("https://youtube.com/test", "/tmp")
        monitor.track_error("test_error", "Test message")
        
        summary = monitor.get_summary()
        self.assertTrue(summary['total_events'] >= 2)
        self.assertIn('download', summary['events_by_type'])
        self.assertIn('error', summary['events_by_type'])

    def test_application_with_monitoring(self):
        """Test Application with monitoring integration"""
        from core.app import Application
        
        app = Application(config_dir=self.temp_dir, debug_mode=True)
        self.assertIsNotNone(app.monitoring)
        self.assertTrue(app.debug_mode)
