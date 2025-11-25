"""🧪 BACKGROUND FEATURES - Chat, files, background tasks"""

import unittest
from pathlib import Path
import tempfile
from core import ChatMonitor, FileManager, BackgroundWorker


class TestChatMonitor(unittest.TestCase):
    def test_extract_video_urls(self):
        monitor = ChatMonitor()
        text = "Check: https://youtube.com/watch?v=test https://vimeo.com/123"
        urls = monitor.extract_urls(text)
        self.assertEqual(len(urls), 2)
        self.assertTrue(all(u['type'] == 'video' for u in urls))

    def test_extract_zip_urls(self):
        monitor = ChatMonitor()
        text = "Download from https://example.com/archive.zip"
        urls = monitor.extract_urls(text)
        self.assertEqual(len(urls), 1)
        self.assertEqual(urls[0]['type'], 'zip')

    def test_classify_urls(self):
        monitor = ChatMonitor()
        self.assertEqual(monitor._classify_url('https://youtube.com/test'), 'video')
        self.assertEqual(monitor._classify_url('https://example.com/file.zip'), 'zip')

    def test_filter_urls(self):
        monitor = ChatMonitor()
        urls = [
            {'url': 'https://youtube.com/test', 'type': 'video'},
            {'url': 'https://example.com/file.zip', 'type': 'zip'},
        ]
        videos = monitor.filter_by_type(urls, ['video'])
        self.assertEqual(len(videos), 1)


class TestFileManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.file_mgr = FileManager(download_dir=self.temp_dir)

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_file_info(self):
        test_file = self.temp_dir / 'test.txt'
        test_file.write_text('hello')
        info = self.file_mgr.get_file_info(test_file)
        self.assertTrue(info['exists'])
        self.assertEqual(info['name'], 'test.txt')

    def test_list_downloads(self):
        (self.temp_dir / 'file1.txt').write_text('1')
        (self.temp_dir / 'file2.txt').write_text('2')
        files = self.file_mgr.list_downloads()
        self.assertEqual(len(files), 2)


class TestBackgroundWorker(unittest.TestCase):
    def test_add_task(self):
        worker = BackgroundWorker()
        worker.add_task('test', lambda: None, interval=1)
        self.assertIn('test', worker.tasks)

    def test_start_stop(self):
        worker = BackgroundWorker()
        worker.add_task('dummy', lambda: None, interval=1)
        worker.start()
        self.assertTrue(worker.running)
        worker.stop()
        import time
        time.sleep(0.1)
        self.assertFalse(worker.running)


if __name__ == '__main__':
    unittest.main(verbosity=2)
