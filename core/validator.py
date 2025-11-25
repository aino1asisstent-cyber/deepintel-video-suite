"""
Validators - Separated Security Responsibilities
"""

import re
from pathlib import Path
from typing import Tuple, Optional
from urllib.parse import urlparse
from .interfaces import IValidator
from .logger import Logger


class UrlValidator(IValidator):
    """Walidacja URL-i - odpowiedzialność #1"""

    def __init__(self, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("UrlValidator")

        self.blacklisted_domains = {
            "malicious.com", "phishing-site.net", "suspicious-downloads.org",
            "fake-video-host.net", "virus-downloads.com", "malware-central.org"
        }

        self.trusted_domains = {
            "youtube.com", "youtu.be", "vimeo.com", "player.vimeo.com",
            "twitch.tv", "clips.twitch.tv", "dailymotion.com"
        }

        self.dangerous_patterns = [
            r'\.exe(\?|$)', r'\.scr(\?|$)', r'\.bat(\?|$)', r'\.cmd(\?|$)',
            r'javascript:', r'data:'
        ]

    def validate(self, data: str) -> Tuple[bool, str]:
        """Waliduj URL"""
        url = data
        try:
            result = urlparse(url)

            # Sprawdzenie struktury
            if not all([result.scheme, result.netloc]):
                return False, "Nieprawidłowa struktura URL"

            # Sprawdzenie protokołu
            if result.scheme not in ['http', 'https']:
                return False, "Tylko HTTP/HTTPS"

            # Sprawdzenie niebezpiecznych wzorców
            for pattern in self.dangerous_patterns:
                if re.search(pattern, url, re.IGNORECASE):
                    return False, f"Niebezpieczny URL: {pattern}"

            # Sprawdzenie czarnej listy
            domain = result.netloc.lower()
            for blacklisted in self.blacklisted_domains:
                if blacklisted in domain:
                    return False, f"Domena na czarnej liście: {blacklisted}"

            self.logger.debug(f"URL validated: {url}")
            return True, "OK"

        except Exception as e:
            self.logger.error(f"Error validating URL: {url}", e)
            return False, str(e)


class FileValidator(IValidator):
    """Walidacja plików - odpowiedzialność #2"""

    def __init__(self, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("FileValidator")
        self.allowed_extensions = {
            '.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv', '.wmv', '.m4v',
            '.zip', '.rar', '.7z'
        }
        self.max_file_size = 500 * 1024 * 1024  # 500MB

    def validate(self, data: str) -> Tuple[bool, str]:
        """Waliduj plik"""
        try:
            file_path = Path(data)

            # Sprawdzenie czy plik istnieje
            if not file_path.exists():
                return False, "Plik nie istnieje"

            # Sprawdzenie rozszerzenia
            if file_path.suffix.lower() not in self.allowed_extensions:
                return False, f"Nieobsługiwane rozszerzenie: {file_path.suffix}"

            # Sprawdzenie rozmiaru
            file_size = file_path.stat().st_size
            if file_size > self.max_file_size:
                return False, f"Plik zbyt duży: {file_size / 1024 / 1024:.1f}MB"

            # Sprawdzenie nagłówka pliku
            with open(file_path, 'rb') as f:
                header = f.read(32)

            # Sprawdzenie magicznych bajtów
            if file_path.suffix.lower() == '.mp4':
                if b'ftyp' not in header:
                    return False, "Niewalidny plik MP4"
            elif file_path.suffix.lower() == '.zip':
                if header[:2] != b'PK':
                    return False, "Niewalidny plik ZIP"

            self.logger.debug(f"File validated: {file_path}")
            return True, "OK"

        except Exception as e:
            self.logger.error(f"Error validating file: {file_path}", e)
            return False, str(e)
