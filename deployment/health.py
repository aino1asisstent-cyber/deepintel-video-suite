"""
🏥 HEALTH CHECKS - Single Responsibility: Service availability checks
"""

import psutil
from datetime import datetime
from typing import Dict, Any


class HealthChecker:
    """Monitors application and system health"""

    def __init__(self, version: str = "2.0.0"):
        self.version = version

    def system_status(self) -> Dict[str, Any]:
        """Get current system metrics"""
        try:
            return {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_usage": psutil.disk_usage('/').percent,
                "disk_free_gb": psutil.disk_usage('/').free / (1024 ** 3),
            }
        except Exception as e:
            return {"error": str(e)}

    def health_check(self, download_queue_size: int = 0) -> Dict[str, Any]:
        """Full health check for liveness probe"""
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": self.version,
            "system": self.system_status(),
            "services": {
                "api": "running",
                "download_queue": download_queue_size,
            }
        }

    def readiness_check(self, checks: Dict[str, bool]) -> Dict[str, Any]:
        """Readiness probe - all dependencies must be available"""
        is_ready = all(checks.values())

        return {
            "status": "ready" if is_ready else "not_ready",
            "timestamp": datetime.utcnow().isoformat(),
            "checks": checks,
            "ready": is_ready
        }
