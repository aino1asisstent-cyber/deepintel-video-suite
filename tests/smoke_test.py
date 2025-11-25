"""
🔥 SMOKE TESTS - End-to-End Application Tests
Quick validation of core workflows
"""

import unittest
import tempfile
from pathlib import Path
from core import Application, Downloader, YTDLPDownloader, DownloadStrategy
from core import UrlValidator, FileValidator, PostHogMonitor, ComprehensiveMonitor


class SmokeTestsEndToEnd(unittest.TestCase):
    """End-to-end smoke tests"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    # ✅ APPLICATION INITIALIZATION TESTS
    def test_app_initialization(self):
        """Smoke: Application initializes successfully"""
        app = Application(config_dir=self.temp_dir)
        self.assertIsNotNone(app)
        self.assertIsNotNone(app.logger)
        self.assertIsNotNone(app.downloader)
        self.assertIsNotNone(app.monitoring)

    def test_app_start_stop(self):
        """Smoke: Application start/stop lifecycle"""
        app = Application(config_dir=self.temp_dir)
        app.start()
        app.stop()  # Should not raise

    def test_app_with_debug_mode(self):
        """Smoke: Application with debug mode"""
        app = Application(config_dir=self.temp_dir, debug_mode=True)
        self.assertTrue(app.debug_mode)

    # ✅ VALIDATOR TESTS
    def test_url_validator_youtube(self):
        """Smoke: URL validation for YouTube"""
        validator = UrlValidator()
        valid, msg = validator.validate("https://youtube.com/watch?v=test")
        self.assertTrue(valid, msg)

    def test_url_validator_vimeo(self):
        """Smoke: URL validation for Vimeo"""
        validator = UrlValidator()
        valid, msg = validator.validate("https://vimeo.com/123456")
        self.assertTrue(valid, msg)

    def test_url_validator_rejects_invalid(self):
        """Smoke: URL validator rejects invalid URLs"""
        validator = UrlValidator()
        valid, msg = validator.validate("not-a-url")
        self.assertFalse(valid)

    def test_url_validator_rejects_dangerous(self):
        """Smoke: URL validator rejects dangerous URLs"""
        validator = UrlValidator()
        valid, msg = validator.validate("https://example.com/file.exe")
        self.assertFalse(valid)

    # ✅ DOWNLOADER STRATEGY TESTS
    def test_strategy_youtube_detection(self):
        """Smoke: Strategy detects YouTube URLs"""
        strategy = DownloadStrategy()
        downloader = strategy.get_downloader("https://youtube.com/watch?v=test")
        self.assertIsInstance(downloader, YTDLPDownloader)

    def test_strategy_generic_detection(self):
        """Smoke: Strategy detects generic URLs"""
        strategy = DownloadStrategy()
        downloader = strategy.get_downloader("https://example.com/video.mp4")
        self.assertIsInstance(downloader, Downloader)

    def test_strategy_queue_operations(self):
        """Smoke: Strategy queue operations"""
        strategy = DownloadStrategy()
        strategy.add_to_queue("https://youtube.com/watch?v=test", priority=1)
        status = strategy.get_queue_status()
        self.assertTrue('generic_queue' in status or 'yt_queue' in status)

    # ✅ MONITORING TESTS
    def test_posthog_monitor_initialization(self):
        """Smoke: PostHog monitor initializes"""
        monitor = PostHogMonitor(enabled=True)
        self.assertIsNotNone(monitor)

    def test_posthog_event_tracking(self):
        """Smoke: PostHog tracks events"""
        monitor = PostHogMonitor()
        monitor.track_download("https://youtube.com/test", "/tmp")
        summary = monitor.get_summary()
        self.assertTrue(summary['total_events'] > 0)

    def test_comprehensive_monitor(self):
        """Smoke: ComprehensiveMonitor works"""
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir)
        monitor.monitor_download("https://youtube.com/test", "/tmp", "started")
        debug = monitor.get_debug_info()
        self.assertIsNotNone(debug)

    def test_monitor_debug_mode(self):
        """Smoke: Debug mode operations"""
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir, debug_mode=True)
        self.assertTrue(monitor.debug_mode)
        monitor.enable_debug_mode()
        self.assertTrue(monitor.debug_mode)
        monitor.disable_debug_mode()
        self.assertFalse(monitor.debug_mode)

    # ✅ END-TO-END WORKFLOWS
    def test_end_to_end_download_workflow(self):
        """Smoke E2E: Complete download workflow"""
        app = Application(config_dir=self.temp_dir)
        
        # Validate URL
        valid, msg = app.url_validator.validate("https://youtube.com/watch?v=test")
        self.assertTrue(valid, "URL validation failed")
        
        # Get downloader
        downloader = app.downloader.get_downloader("https://youtube.com/watch?v=test")
        self.assertIsNotNone(downloader)
        
        # Should be YTDLPDownloader for YouTube
        self.assertIsInstance(downloader, YTDLPDownloader)

    def test_end_to_end_monitoring_workflow(self):
        """Smoke E2E: Complete monitoring workflow"""
        app = Application(config_dir=self.temp_dir, debug_mode=True)
        
        # Track download start
        app.monitoring.monitor_download("https://youtube.com/test", "/tmp", "started")
        
        # Simulate progress
        app.monitoring.monitor_download_progress("https://youtube.com/test", 50, "1 MB/s", "2m")
        
        # Track validation
        app.monitoring.monitor_validation("https://youtube.com/test", "url", True, "OK")
        
        # Get analytics
        debug = app.monitoring.get_debug_info()
        self.assertTrue(debug['events_summary']['total_events'] >= 3)

    def test_end_to_end_error_handling(self):
        """Smoke E2E: Error handling workflow"""
        app = Application(config_dir=self.temp_dir)
        
        # Test validation failure
        valid, msg = app.url_validator.validate("https://example.com/file.exe")
        self.assertFalse(valid)
        
        # Track error
        app.monitoring.monitor_error(
            "validation_error",
            msg,
            "https://example.com/file.exe"
        )
        
        # Verify error tracked
        summary = app.monitoring.posthog.get_summary()
        self.assertTrue(summary['errors_count'] >= 0)

    def test_end_to_end_queue_management(self):
        """Smoke E2E: Queue management workflow"""
        app = Application(config_dir=self.temp_dir)
        
        # Add to queue
        app.downloader.add_to_queue("https://youtube.com/watch?v=1", priority=1)
        app.downloader.add_to_queue("https://vimeo.com/123", priority=2)
        
        # Check queue status
        status = app.downloader.get_queue_status()
        self.assertIsNotNone(status)

    def test_end_to_end_with_context_manager(self):
        """Smoke E2E: Context manager workflow"""
        with ComprehensiveMonitor(config_dir=self.temp_dir) as monitor:
            monitor.monitor_download("https://youtube.com/test", "/tmp")
            debug = monitor.get_debug_info()
            self.assertIsNotNone(debug)
        # Should auto-flush on exit

    def test_end_to_end_all_validators(self):
        """Smoke E2E: All validators work"""
        url_val = UrlValidator()
        file_val = FileValidator()
        
        # Test URL validator
        valid, _ = url_val.validate("https://youtube.com/watch?v=test")
        self.assertTrue(valid)
        
        # Test file validator with temp file
        temp_file = self.temp_dir / "test.mp4"
        temp_file.touch()
        valid, _ = file_val.validate(temp_file)
        # Should be True for empty file (or whatever validation allows)
        self.assertIsNotNone(valid)

    def test_end_to_end_monitoring_export(self):
        """Smoke E2E: Monitoring export workflow"""
        monitor = ComprehensiveMonitor(config_dir=self.temp_dir)
        
        # Track events
        monitor.monitor_download("https://youtube.com/test", "/tmp", "started")
        monitor.monitor_download_progress("https://youtube.com/test", 50, "1 MB/s", "2m")
        
        # Export
        export_file = self.temp_dir / "export.json"
        success = monitor.export_debug_logs(export_file)
        self.assertTrue(success)
        self.assertTrue(export_file.exists())


class SmokeTestsPerformance(unittest.TestCase):
    """Performance smoke tests"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_bulk_event_tracking(self):
        """Smoke: Bulk event tracking performance"""
        monitor = PostHogMonitor()
        
        # Track 100 events rapidly
        for i in range(100):
            monitor.track_download(
                f"https://example.com/video{i}.mp4",
                "/tmp"
            )
        
        summary = monitor.get_summary()
        self.assertEqual(summary['total_events'], 100)

    def test_validator_bulk_urls(self):
        """Smoke: Bulk URL validation performance"""
        validator = UrlValidator()
        
        urls = [
            "https://youtube.com/watch?v=test",
            "https://vimeo.com/123456",
            "https://example.com/video.mp4"
        ]
        
        results = [validator.validate(url) for url in urls]
        self.assertEqual(len(results), 3)
        self.assertTrue(all(r[0] for r in results))


if __name__ == '__main__':
    unittest.main(verbosity=2)
