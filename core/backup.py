"""
Backup Service - Pure Backup Logic
"""

import shutil
import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from .interfaces import IBackup
from .logger import Logger


class BackupService(IBackup):
    """Obsługa backupów - odpowiedzialność"""

    def __init__(self, backup_dir: Optional[Path] = None, logger: Optional['Logger'] = None):
        self.logger = logger or Logger("BackupService")

        if backup_dir is None:
            backup_dir = Path.home() / ".video_downloader" / "backups"

        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

        self.metadata_file = self.backup_dir / "metadata.json"
        self.metadata = self._load_metadata()

    def create_backup(self, label: str = "manual") -> Path:
        """Utwórz backup"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{label}_{timestamp}.zip"
            backup_path = self.backup_dir / backup_name

            # Archiwizuj projekt
            source_dir = Path.cwd()
            shutil.make_archive(
                str(backup_path.with_suffix('')),
                'zip',
                source_dir,
                arcname='.'
            )

            # Zapisz metadane
            self.metadata[backup_name] = {
                'created': datetime.now().isoformat(),
                'label': label,
                'size': backup_path.stat().st_size,
                'path': str(backup_path)
            }
            self._save_metadata()

            self.logger.info(f"Backup created: {backup_name}")
            return backup_path

        except Exception as e:
            self.logger.error(f"Backup creation failed", e)
            raise

    def restore_backup(self, backup_path: Path) -> bool:
        """Przywróć backup"""
        try:
            backup_path = Path(backup_path)

            if not backup_path.exists():
                self.logger.error(f"Backup not found: {backup_path}")
                return False

            # Rozpakuj backup
            extract_dir = Path.cwd() / ".restore_temp"
            shutil.unpack_archive(backup_path, extract_dir)

            self.logger.info(f"Backup restored from: {backup_path}")
            return True

        except Exception as e:
            self.logger.error(f"Restore failed", e)
            return False

    def list_backups(self) -> List[Path]:
        """Listuj dostępne backupy"""
        return list(self.backup_dir.glob("backup_*.zip"))

    def _load_metadata(self) -> dict:
        """Załaduj metadane"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}

    def _save_metadata(self) -> None:
        """Zapisz metadane"""
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            self.logger.error(f"Metadata save failed", e)
