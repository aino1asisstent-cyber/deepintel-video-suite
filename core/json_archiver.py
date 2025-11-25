"""
📁 JSON ARCHIVER - Archive parsed content into JSON with categorization
Single Responsibility: Save parsed content to JSON files organized by topic
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from .logger import Logger


class JsonArchiver:
    """Archives parsed chat/video content into JSON files"""

    def __init__(self, archive_dir: Optional[Path] = None, logger: Optional[Logger] = None):
        self.archive_dir = archive_dir or Path.home() / '.video_downloader' / 'archives'
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger or Logger("JsonArchiver")

    def archive_chat(self, parsed_history: Dict[str, Any], chat_type: str = "gpt") -> Optional[Path]:
        """
        Archive parsed chat to JSON file
        
        Creates: archives/[chat_type]/[title]_[timestamp].json
        """
        try:
            chat_type_dir = self.archive_dir / chat_type
            chat_type_dir.mkdir(parents=True, exist_ok=True)
            
            title = parsed_history['metadata']['title']
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self._sanitize_filename(title)}_{timestamp}.json"
            filepath = chat_type_dir / filename
            
            # Write JSON
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(parsed_history, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f'Chat archived: {filepath}')
            return filepath

        except Exception as e:
            self.logger.error('Archive chat failed', exception=e)
            return None

    def archive_video_metadata(self, video_data: Dict[str, Any]) -> Optional[Path]:
        """
        Archive video download metadata
        
        Creates: archives/videos/[title]_[timestamp].json
        """
        try:
            videos_dir = self.archive_dir / 'videos'
            videos_dir.mkdir(parents=True, exist_ok=True)
            
            title = video_data.get('title', 'video')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{self._sanitize_filename(title)}_{timestamp}.json"
            filepath = videos_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(video_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f'Video metadata archived: {filepath}')
            return filepath

        except Exception as e:
            self.logger.error('Archive video failed', exception=e)
            return None

    def create_index(self, index_type: str = "chats") -> Optional[Path]:
        """
        Create index of all archived content
        
        Creates: archives/index_[type]_[timestamp].json
        """
        try:
            if index_type == "chats":
                items = self._collect_chat_files()
            elif index_type == "videos":
                items = self._collect_video_files()
            else:
                items = self._collect_all_files()
            
            index = {
                'created': datetime.now().isoformat(),
                'type': index_type,
                'count': len(items),
                'items': items
            }
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filepath = self.archive_dir / f'index_{index_type}_{timestamp}.json'
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(index, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f'Index created: {filepath} ({len(items)} items)')
            return filepath

        except Exception as e:
            self.logger.error('Create index failed', exception=e)
            return None

    def search_archives(self, query: str, search_in: str = "all") -> List[Dict]:
        """
        Search through archived JSON files
        
        Returns: List of matching items with metadata
        """
        try:
            results = []
            query_lower = query.lower()
            
            # Determine which directories to search
            if search_in == "chats":
                dirs = [(self.archive_dir / d) for d in ['gpt', 'grok', 'telegram', 'discord', 'whatsapp'] 
                        if (self.archive_dir / d).exists()]
            elif search_in == "videos":
                dirs = [self.archive_dir / 'videos'] if (self.archive_dir / 'videos').exists() else []
            else:
                dirs = list(self.archive_dir.iterdir())
            
            # Search files
            for dir_path in dirs:
                if not dir_path.is_dir():
                    continue
                
                for json_file in dir_path.glob('*.json'):
                    try:
                        with open(json_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        # Search in text
                        if self._search_in_data(data, query_lower):
                            results.append({
                                'file': str(json_file),
                                'type': dir_path.name,
                                'title': data.get('metadata', {}).get('title', 'Unknown'),
                                'matches': self._find_matches(data, query_lower)
                            })
                    except:
                        pass
            
            self.logger.info(f'Search found {len(results)} results for: {query}')
            return results

        except Exception as e:
            self.logger.error('Search archives failed', exception=e)
            return []

    def get_statistics(self) -> Dict[str, Any]:
        """Get archive statistics"""
        try:
            stats = {
                'total_files': 0,
                'by_type': {},
                'total_size_mb': 0,
                'oldest_file': None,
                'newest_file': None
            }
            
            for item in self.archive_dir.rglob('*.json'):
                if item.is_file():
                    stats['total_files'] += 1
                    
                    # File type
                    file_type = item.parent.name
                    if file_type not in stats['by_type']:
                        stats['by_type'][file_type] = 0
                    stats['by_type'][file_type] += 1
                    
                    # Size
                    stats['total_size_mb'] += item.stat().st_size / (1024 * 1024)
                    
                    # Dates
                    mtime = item.stat().st_mtime
                    if not stats['oldest_file'] or mtime < stats['oldest_file']:
                        stats['oldest_file'] = mtime
                    if not stats['newest_file'] or mtime > stats['newest_file']:
                        stats['newest_file'] = mtime
            
            return stats

        except Exception as e:
            self.logger.error('Get statistics failed', exception=e)
            return {}

    def _collect_chat_files(self) -> List[Dict]:
        """Collect all chat archive files"""
        items = []
        for chat_type in ['gpt', 'grok', 'telegram', 'discord', 'whatsapp']:
            dir_path = self.archive_dir / chat_type
            if dir_path.exists():
                for json_file in dir_path.glob('*.json'):
                    try:
                        with open(json_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        items.append({
                            'file': json_file.name,
                            'type': chat_type,
                            'title': data.get('metadata', {}).get('title', 'Unknown'),
                            'messages': data.get('metadata', {}).get('message_count', 0),
                            'created': data.get('metadata', {}).get('created', '')
                        })
                    except (json.JSONDecodeError, IOError) as e:
                        self.logger.warning(f"Failed to read {json_file.name}: {e}")
        return items

    def _collect_video_files(self) -> List[Dict]:
        """Collect all video archive files"""
        items = []
        videos_dir = self.archive_dir / 'videos'
        if videos_dir.exists():
            for json_file in videos_dir.glob('*.json'):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    items.append({
                        'file': json_file.name,
                        'title': data.get('title', 'Unknown'),
                        'url': data.get('url', ''),
                        'created': data.get('created', '')
                    })
                except (json.JSONDecodeError, IOError) as e:
                    self.logger.warning(f"Failed to read {json_file.name}: {e}")
        return items

    def _collect_all_files(self) -> List[Dict]:
        """Collect all archive files"""
        return self._collect_chat_files() + self._collect_video_files()

    def _search_in_data(self, data: Any, query: str) -> bool:
        """Check if query exists in data"""
        try:
            if isinstance(data, dict):
                for v in data.values():
                    if self._search_in_data(v, query):
                        return True
            elif isinstance(data, list):
                for item in data:
                    if self._search_in_data(item, query):
                        return True
            elif isinstance(data, str):
                return query in data.lower()
        except Exception:
            return False
        return False

    def _find_matches(self, data: Any, query: str) -> List[str]:
        """Find specific matches in data"""
        matches: List[str] = []
        try:
            if isinstance(data, dict):
                for k, v in data.items():
                    if isinstance(v, str) and query in v.lower():
                        matches.append(f"{k}: {v[:100]}")
                    elif isinstance(v, (dict, list)):
                        matches.extend(self._find_matches(v, query))
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, (dict, list)):
                        matches.extend(self._find_matches(item, query))
                    elif isinstance(item, str) and query in item.lower():
                        matches.append(item[:100])
        except Exception as e:
            self.logger.warning(f"Error finding matches: {e}")
        return matches[:5]  # Limit to 5 matches

    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for file system"""
        import re
        # Replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Limit length
        return sanitized[:50]
