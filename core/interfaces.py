"""
Core Interfaces - SOLID Principles
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Callable, Optional, Tuple, Union
from pathlib import Path


class IDownloader(ABC):
    """Interface dla pobierania plików"""

    @abstractmethod
    def download(self, url: str, output_path: Path) -> bool:
        """Pobierz plik z URL"""
        pass

    @abstractmethod
    def add_to_queue(self, url: str, priority: int = 0) -> bool:
        """Dodaj URL do kolejki"""
        pass

    @abstractmethod
    def get_queue_status(self) -> Dict:
        """Pobierz status kolejki"""
        pass


class IValidator(ABC):
    """Interface dla walidacji"""

    @abstractmethod
    def validate(self, data: str) -> Tuple[bool, str]:
        """Waliduj dane"""
        pass


class IMonitor(ABC):
    """Interface dla monitorowania"""

    @abstractmethod
    def start(self) -> None:
        """Rozpocznij monitoring"""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Zatrzymaj monitoring"""
        pass

    @abstractmethod
    def get_stats(self) -> Dict:
        """Pobierz statystyki"""
        pass


class IBackup(ABC):
    """Interface dla backupów"""

    @abstractmethod
    def create_backup(self, label: str = "manual") -> Path:
        """Utwórz backup"""
        pass

    @abstractmethod
    def restore_backup(self, backup_path: Path) -> bool:
        """Przywróć backup"""
        pass

    @abstractmethod
    def list_backups(self) -> List[Path]:
        """Listuj dostępne backupy"""
        pass


class ILogger(ABC):
    """Interface dla logowania"""

    @abstractmethod
    def info(self, message: str) -> None:
        """Loguj informację"""
        pass

    @abstractmethod
    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Loguj błąd"""
        pass

    @abstractmethod
    def debug(self, message: str) -> None:
        """Loguj debug"""
        pass
