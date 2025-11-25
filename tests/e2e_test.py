"""
🚀 END-TO-END INTEGRATION TESTS
Complete application workflows validation
"""

import unittest
import tempfile
from pathlib import Path
from core import Application, PostHogMonitor


class E2EIntegrationTests(unittest.TestCase):
    """Complete end-to-end workflows"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_e2e_full_workflow(self):
        """✅ E2E: Complete application workflow"""
        app = Application(config_dir=self.temp_dir, debug_mode=True)
        app.start()
        
        try:
            # 1. Initialize monitoring
            self.assertIsNotNone(app.monitoring)
            
            # 2. Validate YouTube URL
            valid, msg = app.url_validator.validate(
                "https://youtube.com/watch?v=dQw4w9WgXcQ"
            )
            self.assertTrue(valid, f"YouTube URL validation failed: {msg}")
            
            # 3. Select downloader (should be YTDLPDownloader)
            downloader = app.downloader.get_downloader(
                "https://youtube.com/watch?v=dQw4w9WgXcQ"
            )
            from core import YTDLPDownloader
            self.assertIsInstance(downloader, YTDLPDownloader)
            
            # 4. Track download start
            app.monitoring.monitor_download(
                "https://youtube.com/watch?v=dQw4w9WgXcQ",
                str(self.temp_dir),
                "started"
            )
            
            # 5. Simulate progress tracking
            app.monitoring.monitor_download_progress(
                "https://youtube.com/watch?v=dQw4w9WgXcQ",
                25.5,
                "2.5 MB/s",
                "3m 45s"
            )
            
            # 6. Validate generic URL
            valid, msg = app.url_validator.validate(
                "https://example.com/video.mp4"
            )
            self.assertTrue(valid, f"Generic URL validation failed: {msg}")
            
            # 7. Select generic downloader
            generic_downloader = app.downloader.get_downloader(
                "https://example.com/video.mp4"
            )
            from core import Downloader
            self.assertIsInstance(generic_downloader, Downloader)
            
            # 8. Track validation
            app.monitoring.monitor_validation(
                "https://youtube.com/watch?v=dQw4w9WgXcQ",
                "url",
                True,
                "OK"
            )
            
            # 9. Get analytics
            debug = app.monitoring.get_debug_info()
            self.assertTrue(debug['events_summary']['total_events'] >= 3)
            
            # 10. Export logs
            export_path = self.temp_dir / "e2e_export.json"
            success = app.monitoring.export_debug_logs(export_path)
            self.assertTrue(success)
            self.assertTrue(export_path.exists())
            
        finally:
            app.stop()

    def test_e2e_error_handling(self):
        """✅ E2E: Error handling workflow"""
        app = Application(config_dir=self.temp_dir)
        
        # Try invalid URL
        valid, msg = app.url_validator.validate("malicious.exe download")
        self.assertFalse(valid)
        
        # Track the error
        app.monitoring.monitor_error(
            "invalid_url",
            msg,
            "malicious.exe download"
        )
        
        summary = app.monitoring.posthog.get_summary()
        self.assertTrue(summary['total_events'] >= 1)

    def test_e2e_queue_operations(self):
        """✅ E2E: Queue management"""
        app = Application(config_dir=self.temp_dir)
        
        # Queue YouTube download
        app.downloader.add_to_queue(
            "https://youtube.com/watch?v=1",
            priority=1
        )
        
        # Queue Vimeo download
        app.downloader.add_to_queue(
            "https://vimeo.com/123456",
            priority=2
        )
        
        # Check status
        status = app.downloader.get_queue_status()
        self.assertIsNotNone(status)

    def test_e2e_monitoring_workflows(self):
        """✅ E2E: All monitoring workflows"""
        monitor = PostHogMonitor()
        
        # Track download lifecycle
        monitor.track_download("https://youtube.com/test", "/tmp", "started")
        monitor.track_progress("https://youtube.com/test", 50, "1 MB/s", "2m")
        monitor.track_validation("https://youtube.com/test", "url", True)
        monitor.track_error("test_error", "Test message", "https://youtube.com/test")
        monitor.track_system_metrics(45, 62, 78, 2)
        monitor.track_backup("manual", "completed", 10, 1024)
        
        summary = monitor.get_summary()
        self.assertEqual(summary['total_events'], 6)

    def test_e2e_all_url_types(self):
        """✅ E2E: Validate all URL types"""
        validator = app.url_validator if hasattr(self, 'app') else __import__('core').UrlValidator()
        
        urls_valid = [
            ("https://youtube.com/watch?v=test", "YouTube"),
            ("https://youtu.be/test", "YouTube Short"),
            ("https://vimeo.com/123456", "Vimeo"),
            ("https://twitch.tv/user", "Twitch"),
            ("https://example.com/video.mp4", "Generic MP4"),
        ]
        
        for url, label in urls_valid:
            valid, msg = validator.validate(url)
            self.assertTrue(valid, f"{label} failed: {msg}")

    def test_e2e_dangerous_urls(self):
        """✅ E2E: Block dangerous URLs"""
        validator = __import__('core').UrlValidator()
        
        urls_dangerous = [
            "https://example.com/file.exe",
            "https://example.com/script.scr",
            "https://example.com/batch.bat",
            "javascript:void(0)",
        ]
        
        for url in urls_dangerous:
            valid, msg = validator.validate(url)
            self.assertFalse(valid, f"Should reject: {url}")

    def test_e2e_application_lifecycle(self):
        """✅ E2E: Full application lifecycle"""
        app = Application(config_dir=self.temp_dir, debug_mode=True)
        
        # Verify initialization
        self.assertIsNotNone(app.logger)
        self.assertIsNotNone(app.monitoring)
        self.assertIsNotNone(app.downloader)
        self.assertTrue(app.debug_mode)
        
        # Start
        app.start()
        self.assertIsNotNone(app.system_monitor)
        self.assertIsNotNone(app.download_monitor)
        
        # Get status
        status = app.get_status()
        self.assertIn('system', status)
        self.assertIn('downloads', status)
        self.assertIn('queue', status)
        
        # Stop
        app.stop()


class E2EPerformanceTests(unittest.TestCase):
    """Performance validation"""

    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_performance_bulk_tracking(self):
        """✅ PERF: Bulk event tracking"""
        monitor = PostHogMonitor()
        
        # Track 100 events
        for i in range(100):
            monitor.track_download(
                f"https://example.com/video{i}.mp4",
                "/tmp",
                "queued"
            )
        
        summary = monitor.get_summary()
        self.assertEqual(summary['total_events'], 100)

    def test_performance_monitoring_overhead(self):
        """✅ PERF: Monitoring overhead minimal"""
        import time
        
        app = Application(config_dir=self.temp_dir)
        
        start = time.time()
        for i in range(50):
            app.monitoring.monitor_download(
                f"https://example.com/video{i}.mp4",
                "/tmp",
                "started"
            )
        elapsed = time.time() - start
        
        # Should complete 50 events in less than 1 second
        self.assertLess(elapsed, 1.0, f"Too slow: {elapsed}s for 50 events")


if __name__ == '__main__':
    unittest.main(verbosity=2)
