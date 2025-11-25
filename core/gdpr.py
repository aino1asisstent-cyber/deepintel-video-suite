"""
GDPR/RODO Compliance Module
User consent, data deletion, privacy management
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from .logger import Logger


class GDPRCompliance:
    """GDPR/RODO compliance manager"""

    def __init__(self,
                 data_dir: Optional[Path] = None,
                 logger: Optional['Logger'] = None):
        self.data_dir = data_dir or Path.home() / ".video_downloader"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger or Logger("GDPR")

        self.consent_file = self.data_dir / "gdpr_consent.json"
        self.audit_file = self.data_dir / "gdpr_audit.json"

        self._load_consents()

    def _load_consents(self) -> None:
        """Load existing consent records"""
        try:
            if self.consent_file.exists():
                with open(self.consent_file, 'r') as f:
                    self.consents = json.load(f)
            else:
                self.consents = {}
        except Exception as e:
            self.logger.error("Failed to load consents", e)
            self.consents = {}

    def _save_consents(self) -> None:
        """Persist consent records"""
        try:
            with open(self.consent_file, 'w') as f:
                json.dump(self.consents, f, indent=2)
        except Exception as e:
            self.logger.error("Failed to save consents", e)

    def request_consent(self, user_id: str, consent_text: Optional[str] = None) -> Dict:
        """
        Request explicit user consent

        Returns consent form with required checkboxes
        """
        return {
            'user_id': user_id,
            'consent_form': {
                'download_videos': 'I consent to download videos',
                'monitor_chats': 'I consent to scan chat applications',
                'analytics':
                'I consent to send analytics to PostHog (optional)',
                'auto_backup': 'I consent to automatic backups'
            },
            'privacy_policy': 'https://example.com/privacy',
            'contact': 'privacy@example.com'
        }

    def accept_consent(self, user_id: str,
                       consent_options: Dict[str, bool]) -> bool:
        """
        Record user's explicit consent

        Args:
            user_id: User identifier
            consent_options: Dict of consented features

        Returns:
            True if consent recorded
        """
        try:
            self.consents[user_id] = {
                'timestamp': datetime.utcnow().isoformat(),
                'consent_version': '1.0',
                'options': consent_options,
                'ip_hash': self._hash_ip(),
            }
            self._save_consents()

            self._audit_log('consent_accepted', user_id, consent_options)
            self.logger.info(f"Consent accepted: {user_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to accept consent: {user_id}", e)
            return False

    def check_consent(self, user_id: str, feature: Optional[str] = None) -> bool:
        """
        Check if user has given consent

        Args:
            user_id: User identifier
            feature: Specific feature (download_videos, monitor_chats, etc)

        Returns:
            True if consent given for feature
        """
        if user_id not in self.consents:
            self.logger.warning(f"No consent found for user: {user_id}")
            return False

        if feature:
            return self.consents[user_id].get('options',
                                              {}).get(feature, False)

        return True

    def get_consent_date(self, user_id: str) -> Optional[str]:
        """Get when user accepted consent"""
        if user_id in self.consents:
            return self.consents[user_id].get('timestamp')
        return None

    def withdraw_consent(self, user_id: str, feature: Optional[str] = None) -> bool:
        """
        User withdraws consent

        Args:
            user_id: User identifier
            feature: Specific feature (or all if None)
        """
        try:
            if user_id not in self.consents:
                return False

            if feature:
                self.consents[user_id]['options'][feature] = False
            else:
                self.consents[user_id]['options'] = {}

            self._save_consents()
            self._audit_log('consent_withdrawn', user_id, {'feature': feature})
            self.logger.info(f"Consent withdrawn: {user_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to withdraw consent: {user_id}", e)
            return False

    def right_to_access(self, user_id: str) -> Dict:
        """
        GDPR Right to Access - Get all user's personal data

        Returns all data collected about user
        """
        try:
            data = {
                'user_id': user_id,
                'request_date': datetime.utcnow().isoformat(),
                'consent_record': self.consents.get(user_id),
                'audit_log': self._get_user_audit_log(user_id),
            }
            self._audit_log('right_to_access_requested', user_id)
            self.logger.info(f"Right to access: {user_id}")
            return data
        except Exception as e:
            self.logger.error(f"Failed to get user data: {user_id}", e)
            return {}

    def right_to_forget(self, user_id: str, confirm: bool = False) -> bool:
        """
        GDPR Right to Forget - Delete all user's personal data

        Args:
            user_id: User identifier
            confirm: Must be True to confirm deletion

        Returns:
            True if deletion successful
        """
        if not confirm:
            self.logger.warning(
                f"Right to forget requested without confirmation: {user_id}")
            return False

        try:
            # 1. Delete consent record
            if user_id in self.consents:
                del self.consents[user_id]
                self._save_consents()

            # 2. Delete audit logs
            self._delete_user_audit_log(user_id)

            # 3. Log deletion (for compliance)
            self._audit_log('right_to_forget_exercised', user_id)

            self.logger.info(f"User data deleted (Right to Forget): {user_id}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to delete user data: {user_id}", e)
            return False

    def anonymize_old_logs(self, days: int = 30) -> int:
        """
        Auto-delete logs older than N days
        (Data minimization principle)

        Returns:
            Number of records anonymized
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            anonymized = 0

            if self.audit_file.exists():
                with open(self.audit_file, 'r') as f:
                    logs = json.load(f)

                # Filter out old logs
                new_logs = []
                for log in logs:
                    log_date = datetime.fromisoformat(log.get('timestamp', ''))
                    if log_date > cutoff_date:
                        new_logs.append(log)
                    else:
                        anonymized += 1

                # Save filtered logs
                with open(self.audit_file, 'w') as f:
                    json.dump(new_logs, f, indent=2)

            self.logger.info(f"Anonymized {anonymized} old log records")
            return anonymized

        except Exception as e:
            self.logger.error("Failed to anonymize logs", e)
            return 0

    def _audit_log(self, action: str, user_id: str, data: Optional[Dict] = None) -> None:
        """Record action for compliance audit trail"""
        try:
            audit_entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'action': action,
                'user_id': user_id,
                'data': data or {},
            }

            # Load existing logs
            logs = []
            if self.audit_file.exists():
                with open(self.audit_file, 'r') as f:
                    logs = json.load(f)

            # Append new entry
            logs.append(audit_entry)

            # Save
            with open(self.audit_file, 'w') as f:
                json.dump(logs, f, indent=2)

        except Exception as e:
            self.logger.error(f"Failed to audit log: {action}", e)

    def _get_user_audit_log(self, user_id: str) -> List[Dict]:
        """Get all audit entries for user"""
        try:
            if not self.audit_file.exists():
                return []

            with open(self.audit_file, 'r') as f:
                logs = json.load(f)

            return [log for log in logs if log.get('user_id') == user_id]
        except Exception as e:
            self.logger.error(f"Failed to get audit log: {user_id}", e)
            return []

    def _delete_user_audit_log(self, user_id: str) -> None:
        """Delete all audit entries for user"""
        try:
            if not self.audit_file.exists():
                return

            with open(self.audit_file, 'r') as f:
                logs = json.load(f)

            # Filter out user's logs
            new_logs = [log for log in logs if log.get('user_id') != user_id]

            with open(self.audit_file, 'w') as f:
                json.dump(new_logs, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to delete audit log: {user_id}", e)

    @staticmethod
    def _hash_ip() -> str:
        """Hash user's IP for audit (not storing raw IP)"""
        import socket
        import hashlib
        try:
            hostname = socket.gethostname()
            return hashlib.sha256(hostname.encode()).hexdigest()[:16]
        except:
            return "unknown"

    def get_privacy_policy(self) -> str:
        """Return privacy policy text"""
        return """
VIDEO DOWNLOADER - PRIVACY POLICY

1. DATA COLLECTION
   - We collect: URLs downloaded, timestamps, system metrics
   - We DON'T collect: Passwords, personal messages, identity

2. YOUR CONSENT
   - Explicit opt-in required before any downloads
   - You can withdraw consent anytime
   - Feature-specific consent options

3. YOUR RIGHTS (GDPR/RODO)
   - Right to Access: Get all data we have about you
   - Right to Forget: We delete all your personal data
   - Right to Rectification: Correct your information
   - Data Portability: Export your data in JSON format

4. DATA RETENTION
   - Logs kept for 30 days (then auto-deleted)
   - Consent records: Until you ask for deletion
   - Download history: Until you delete

5. CONTACT
   - Privacy Officer: privacy@example.com
   - DPA Contact: dpa@example.com
   - Complaints: Your local data protection authority
"""
