"""
🎬 VIDEO METADATA - Extract & parse video metadata
Single Responsibility: Parse video download metadata, organize by source
"""

from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path


class VideoMetadata:
    """Extracts and organizes video metadata"""

    def __init__(self):
        self.video_types = {
            'youtube': 'YouTube',
            'vimeo': 'Vimeo',
            'twitch': 'Twitch',
            'tiktok': 'TikTok',
            'instagram': 'Instagram',
        }

    def parse_video(self, url: str, title: str, filepath: Path, 
                   format: str = "mp4", quality: str = "1080p", 
                   duration: int = 0, source_chat: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse video download metadata
        
        Returns:
            Complete video metadata dict
        """
        video_type = self._detect_type(url)
        
        return {
            'url': url,
            'type': video_type,
            'title': title,
            'filepath': str(filepath) if filepath else None,
            'format': format,
            'quality': quality,
            'duration_seconds': duration,
            'size_mb': filepath.stat().st_size / (1024 * 1024) if filepath and filepath.exists() else 0,
            'downloaded_at': datetime.now().isoformat(),
            'extracted_from_chat': source_chat,
            'metadata': {
                'downloaded': True,
                'playable': True,
                'backup': False
            }
        }

    def categorize_videos(self, videos: list) -> Dict[str, list]:
        """Categorize videos by type and source"""
        categorized = {
            'by_type': {},
            'by_chat': {},
            'by_quality': {},
            'total_size_mb': 0
        }
        
        for video in videos:
            vtype = video.get('type', 'unknown')
            chat = video.get('extracted_from_chat', 'direct')
            quality = video.get('quality', 'unknown')
            size = video.get('size_mb', 0)
            
            # By type
            if vtype not in categorized['by_type']:
                categorized['by_type'][vtype] = []
            categorized['by_type'][vtype].append(video)
            
            # By chat source
            if chat not in categorized['by_chat']:
                categorized['by_chat'][chat] = []
            categorized['by_chat'][chat].append(video)
            
            # By quality
            if quality not in categorized['by_quality']:
                categorized['by_quality'][quality] = []
            categorized['by_quality'][quality].append(video)
            
            # Total size
            categorized['total_size_mb'] += size
        
        return categorized

    def _detect_type(self, url: str) -> str:
        """Detect video platform type"""
        url_lower = url.lower()
        
        for key, name in self.video_types.items():
            if key in url_lower:
                return key
        
        return 'generic'

    def get_summary(self, videos: list) -> Dict[str, Any]:
        """Get videos summary"""
        if not videos:
            return {'count': 0, 'total_size_mb': 0}
        
        total_size = sum(v.get('size_mb', 0) for v in videos)
        total_duration = sum(v.get('duration_seconds', 0) for v in videos)
        
        return {
            'total_videos': len(videos),
            'total_size_mb': total_size,
            'total_duration_hours': total_duration / 3600,
            'formats': list(set(v.get('format', 'unknown') for v in videos)),
            'types': list(set(v.get('type', 'unknown') for v in videos))
        }
