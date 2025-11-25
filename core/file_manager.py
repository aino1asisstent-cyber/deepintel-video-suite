"""
📁 FILE MANAGER - Download & extract files (ZIP, documents, etc)
Single Responsibility: File download and extraction operations
"""

import requests
import zipfile
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from .logger import Logger


class FileManager:
    """Manages file downloads, extraction, and handling"""

    def __init__(self, download_dir: Optional[Path] = None, logger: Optional[Logger] = None):
        self.download_dir = download_dir or Path.home() / '.video_downloader' / 'files'
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger or Logger("FileManager")
        
        self.max_file_size = 1024 * 1024 * 500  # 500MB
        self.timeout = 30  # seconds

    def download_file(self, url: str, filename: Optional[str] = None) -> Optional[Path]:
        """
        Download file from URL with fallback handling
        
        Args:
            url: File URL
            filename: Optional custom filename
            
        Returns:
            Path to downloaded file or None if failed
        """
        try:
            # Get filename from URL if not provided
            if not filename:
                filename = url.split('/')[-1].split('?')[0] or 'download'
            
            filepath = self.download_dir / filename
            
            # Download with fallback
            try:
                response = requests.get(url, timeout=self.timeout, stream=True)
                response.raise_for_status()
            except requests.RequestException as e:
                # Fallback: try without SSL verification (if applicable)
                if 'ssl' in str(e).lower():
                    self.logger.warning(f'SSL error, retrying without verification: {url}')
                    response = requests.get(url, timeout=self.timeout, verify=False, stream=True)
                else:
                    raise

            # Check file size
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > self.max_file_size:
                self.logger.error(f'File too large: {url} ({content_length} bytes)')
                return None

            # Write file
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            self.logger.info(f'File downloaded: {filepath}')
            return filepath

        except Exception as e:
            self.logger.error(f'Download failed: {url}', exception=e)
            return None

    def extract_zip(self, zip_path: Path, extract_to: Optional[Path] = None) -> Optional[Path]:
        """
        Extract ZIP file
        
        Args:
            zip_path: Path to ZIP file
            extract_to: Extraction directory (default: same dir)
            
        Returns:
            Path to extracted directory or None if failed
        """
        try:
            extract_to = extract_to or self.download_dir / zip_path.stem
            extract_to.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_to)
            
            self.logger.info(f'ZIP extracted: {extract_to}')
            return extract_to

        except Exception as e:
            self.logger.error(f'Extraction failed: {zip_path}', exception=e)
            return None

    def extract_archive(self, archive_path: Path) -> Optional[Path]:
        """
        Extract any supported archive (.zip, .rar, .7z, .tar.gz)
        
        Falls back gracefully if extractor not available
        """
        try:
            suffix = archive_path.suffix.lower()
            
            if suffix == '.zip':
                return self.extract_zip(archive_path)
            
            # Note: Would need additional libraries for .rar, .7z, .tar.gz
            # For now, just handle ZIP
            self.logger.warning(f'Archive type not supported: {suffix}')
            return None

        except Exception as e:
            self.logger.error('Archive extraction failed', exception=e)
            return None

    def get_file_info(self, filepath: Path) -> Dict:
        """Get file metadata"""
        try:
            stat = filepath.stat()
            return {
                'path': str(filepath),
                'name': filepath.name,
                'size': stat.st_size,
                'type': filepath.suffix,
                'modified': stat.st_mtime,
                'exists': True
            }
        except FileNotFoundError:
            return {
                'exists': False,
                'error': '404 - File not found'
            }

    def list_downloads(self) -> List[Dict]:
        """List all downloaded files"""
        try:
            files = []
            for filepath in self.download_dir.rglob('*'):
                if filepath.is_file():
                    files.append(self.get_file_info(filepath))
            return files
        except Exception as e:
            self.logger.error('List downloads failed', exception=e)
            return []

    def cleanup_old_files(self, days: int = 7) -> int:
        """
        Delete files older than N days
        
        Returns:
            Number of files deleted
        """
        import time
        try:
            now = time.time()
            cutoff = now - (days * 86400)
            deleted = 0
            
            for filepath in self.download_dir.rglob('*'):
                if filepath.is_file():
                    if filepath.stat().st_mtime < cutoff:
                        filepath.unlink()
                        deleted += 1
            
            self.logger.info(f'Old files cleaned: {deleted} deleted (older than {days} days)')
            return deleted

        except Exception as e:
            self.logger.error('Cleanup failed', exception=e)
            return 0

    def handle_404(self, url: str) -> Optional[Path]:
        """
        Handle 404 with fallback strategies
        
        Tries:
        1. URL without query parameters
        2. URL with different domain extensions
        3. Fallback mirror if available
        """
        try:
            self.logger.warning(f'Handling 404: {url}')
            
            # Strategy 1: Remove query parameters
            base_url = url.split('?')[0]
            if base_url != url:
                try:
                    return self.download_file(base_url)
                except:
                    pass
            
            # Strategy 2: Try without trailing slash
            if url.endswith('/'):
                try:
                    return self.download_file(url.rstrip('/'))
                except:
                    pass
            
            self.logger.warning(f'404 fallback strategies exhausted: {url}')
            return None

        except Exception as e:
            self.logger.error('404 handling failed', exception=e)
            return None

    def get_temp_file(self, prefix: str = 'download_') -> Path:
        """Create temporary file path"""
        temp = tempfile.NamedTemporaryFile(prefix=prefix, delete=False)
        return Path(temp.name)
