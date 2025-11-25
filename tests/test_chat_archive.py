"""🧪 CHAT ARCHIVE SYSTEM - Parse & archive chats to JSON"""

import unittest
import tempfile
import json
from pathlib import Path
from core import ChatParser, JsonArchiver


class TestChatParser(unittest.TestCase):
    def setUp(self):
        self.parser = ChatParser()

    def test_parse_message_with_code(self):
        message = """
        Here's a Python function:
        ```python
        def hello():
            print("Hello")
        ```
        Check YouTube: https://youtube.com/watch?v=test
        """
        parsed = self.parser.parse_message(message, sender="assistant")
        
        self.assertTrue(parsed['has_code'])
        self.assertEqual(len(parsed['code_blocks']), 1)
        self.assertEqual(len(parsed['links']), 1)
        self.assertEqual(parsed['links'][0]['type'], 'video')

    def test_parse_chat_history(self):
        messages = [
            {'text': 'How to write Python?', 'sender': 'user'},
            {'text': '```python\ndef foo():\n    pass\n```', 'sender': 'assistant'},
            {'text': 'Check this: https://github.com/repo', 'sender': 'user'}
        ]
        
        history = self.parser.parse_chat_history(messages, chat_title="Python Learning")
        
        self.assertEqual(history['metadata']['message_count'], 3)
        self.assertEqual(len(history['links']), 1)
        self.assertEqual(history['links'][0]['type'], 'code')
        self.assertTrue('python' in history['topics'])

    def test_categorize_content(self):
        messages = [
            {'text': 'What is?', 'sender': 'user'},
            {'text': '```python\ncode\n```', 'sender': 'assistant'},
        ]
        
        history = self.parser.parse_chat_history(messages)
        categorized = self.parser.categorize_content(history)
        
        self.assertTrue('code' in categorized)
        self.assertTrue('questions' in categorized)
        self.assertIn('user', categorized['by_sender'])


class TestJsonArchiver(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp())
        self.archiver = JsonArchiver(archive_dir=self.temp_dir)

    def tearDown(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_archive_chat(self):
        chat_data = {
            'metadata': {'title': 'Python Tips', 'message_count': 5},
            'messages': [{'text': 'test'}]
        }
        
        filepath = self.archiver.archive_chat(chat_data, chat_type='gpt')
        
        self.assertTrue(filepath.exists())
        with open(filepath) as f:
            loaded = json.load(f)
        self.assertEqual(loaded['metadata']['title'], 'Python Tips')

    def test_search_archives(self):
        # Create test files
        chat1 = {'metadata': {'title': 'Python'}, 'messages': [{'text': 'Django framework'}]}
        chat2 = {'metadata': {'title': 'JavaScript'}, 'messages': [{'text': 'React library'}]}
        
        self.archiver.archive_chat(chat1, 'gpt')
        self.archiver.archive_chat(chat2, 'gpt')
        
        # Search
        results = self.archiver.search_archives('Django', search_in='chats')
        self.assertGreater(len(results), 0)

    def test_get_statistics(self):
        chat = {'metadata': {'title': 'Test'}, 'messages': [{'text': 'test'}]}
        self.archiver.archive_chat(chat, 'gpt')
        
        stats = self.archiver.get_statistics()
        self.assertGreater(stats['total_files'], 0)
        self.assertIn('gpt', stats['by_type'])


class TestIntegration(unittest.TestCase):
    def test_full_workflow(self):
        """Test full: parse chat -> categorize -> archive"""
        temp_dir = Path(tempfile.mkdtemp())
        
        parser = ChatParser()
        archiver = JsonArchiver(archive_dir=temp_dir)
        
        # Real chat example
        messages = [
            {'text': 'How to download videos?', 'sender': 'user'},
            {
                'text': '''Use yt-dlp:
                ```python
                from yt_dlp import YoutubeDL
                ydl = YoutubeDL({'format': 'best'})
                ydl.download([url])
                ```
                See: https://github.com/yt-dlp/yt-dlp
                ''',
                'sender': 'assistant'
            },
            {'text': 'Great! https://youtube.com/watch?v=test', 'sender': 'user'}
        ]
        
        # Parse
        history = parser.parse_chat_history(messages, "Video Download")
        categorized = parser.categorize_content(history)
        
        # Archive
        archive_path = archiver.archive_chat(history, 'gpt')
        
        # Verify
        with open(archive_path) as f:
            archived = json.load(f)
        
        self.assertEqual(archived['metadata']['title'], 'Video Download')
        self.assertEqual(len(archived['code_blocks']), 1)
        self.assertGreater(len(archived['links']), 0)
        self.assertIn('python', archived['topics'])
        
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir)


if __name__ == '__main__':
    unittest.main(verbosity=2)
