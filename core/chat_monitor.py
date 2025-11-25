"""
💬 CHAT MONITOR - Background service monitoring chat apps for links
Single Responsibility: Detect & extract URLs from chat messages
"""

import re
from typing import List, Dict, Tuple
from pathlib import Path
from .logger import Logger


class ChatMonitor:
    """Monitors chats for video links and ZIP files"""

    def __init__(self, logger: Logger = None):
        self.logger = logger or Logger("ChatMonitor")
        
        # Supported chat apps
        self.chat_sources = {
            'gpt': self._scan_gpt,
            'grok': self._scan_grok,
            'telegram': self._scan_telegram,
            'discord': self._scan_discord,
            'whatsapp': self._scan_whatsapp,
        }

    def scan_all_chats(self) -> List[Dict]:
        """
        Scan all available chat sources for links
        
        Returns:
            List of detected links with metadata
        """
        results = []
        
        for source, scanner in self.chat_sources.items():
            try:
                links = scanner()
                if links:
                    for link in links:
                        results.append({
                            'source': source,
                            'link': link['url'],
                            'type': link['type'],  # 'video', 'zip', 'file'
                            'timestamp': link.get('timestamp'),
                            'context': link.get('context', '')
                        })
                    self.logger.info(f'Found {len(links)} links in {source}')
            except Exception as e:
                self.logger.warning(f'Failed to scan {source}', exception=str(e))
        
        return results

    def extract_urls(self, text: str) -> List[Dict]:
        """
        Extract URLs from text and classify them
        
        Returns:
            List of dicts with url, type, confidence
        """
        # URL pattern (comprehensive)
        url_pattern = r'https?://[^\s]+|www\.[^\s]+'
        
        urls = []
        for match in re.finditer(url_pattern, text):
            url = match.group(0)
            url_type = self._classify_url(url)
            urls.append({
                'url': url,
                'type': url_type,
                'confidence': 0.95
            })
        
        return urls

    def _classify_url(self, url: str) -> str:
        """Classify URL type"""
        url_lower = url.lower()
        
        # Video platforms
        if any(platform in url_lower for platform in 
               ['youtube', 'vimeo', 'twitch', 'dailymotion', 'tiktok', 'instagram']):
            return 'video'
        
        # Archive files
        if any(ext in url_lower for ext in ['.zip', '.rar', '.7z', '.tar.gz']):
            return 'zip'
        
        # Media files
        if any(ext in url_lower for ext in 
               ['.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv']):
            return 'video'
        
        # Documents
        if any(ext in url_lower for ext in ['.pdf', '.doc', '.xlsx', '.pptx']):
            return 'document'
        
        # Generic file
        if '.' in url_lower[-10:]:
            return 'file'
        
        return 'link'

    def _scan_gpt(self) -> List[Dict]:
        """Scan ChatGPT chat history (if accessible)"""
        try:
            # ChatGPT stores conversations in localStorage/IndexedDB
            # For now, return empty - would need browser automation
            return []
        except Exception as e:
            self.logger.debug('GPT scan failed', exception=str(e))
            return []

    def _scan_grok(self) -> List[Dict]:
        """Scan Grok (X.com) chat history"""
        try:
            # Similar to GPT - would need browser access
            return []
        except Exception as e:
            self.logger.debug('Grok scan failed', exception=str(e))
            return []

    def _scan_telegram(self) -> List[Dict]:
        """Scan Telegram chat messages"""
        try:
            # Telegram stores chats in ~/Telegram Desktop/
            from pathlib import Path
            import json
            
            telegram_path = Path.home() / 'Telegram Desktop'
            if not telegram_path.exists():
                return []
            
            # Mock: would parse Telegram's database
            return []
        except Exception as e:
            self.logger.debug('Telegram scan failed', exception=str(e))
            return []

    def _scan_discord(self) -> List[Dict]:
        """Scan Discord chat messages"""
        try:
            # Discord stores cache in AppData/Local/Discord/Cache
            discord_path = Path.home() / '.discord'
            if not discord_path.exists():
                return []
            
            # Mock: would parse Discord's database
            return []
        except Exception as e:
            self.logger.debug('Discord scan failed', exception=str(e))
            return []

    def _scan_whatsapp(self) -> List[Dict]:
        """Scan WhatsApp messages"""
        try:
            # WhatsApp stores messages in ~/.Wa­‌tsApp
            whatsapp_path = Path.home() / '.WhatsApp'
            if not whatsapp_path.exists():
                return []
            
            # Mock: would parse WhatsApp's database
            return []
        except Exception as e:
            self.logger.debug('WhatsApp scan failed', exception=str(e))
            return []

    def filter_by_type(self, urls: List[Dict], types: List[str]) -> List[Dict]:
        """Filter URLs by type"""
        return [u for u in urls if u['type'] in types]

    def has_video_links(self, urls: List[Dict]) -> bool:
        """Check if any video links present"""
        return any(u['type'] == 'video' for u in urls)

    def has_file_links(self, urls: List[Dict]) -> bool:
        """Check if any file/ZIP links present"""
        return any(u['type'] in ['zip', 'file'] for u in urls)
