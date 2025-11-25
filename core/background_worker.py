"""
⚙️ BACKGROUND WORKER - Background tasks (monitoring, downloads, cleanup)
Single Responsibility: Execute background tasks asynchronously
"""

import threading
import time
from typing import Callable, Dict, List, Optional, Any
from datetime import datetime
from .logger import Logger


class BackgroundWorker:
    """Manages background tasks and scheduled operations"""

    def __init__(self, logger: Optional[Logger] = None):
        if logger is None:
            logger = Logger("BackgroundWorker")
        self.logger: Logger = logger
        self.tasks: Dict[str, Dict] = {}
        self.running = False
        self.thread: Optional[threading.Thread] = None

    def add_task(self, name: str, func: Callable, interval: int = 60) -> None:
        """
        Add background task
        
        Args:
            name: Task name
            func: Callable function
            interval: Execution interval in seconds
        """
        self.tasks[name] = {
            'func': func,
            'interval': interval,
            'last_run': 0,
            'enabled': True,
            'runs': 0,
            'errors': 0
        }
        self.logger.info(f'Task added: {name} (interval={interval}s)')

    def start(self) -> None:
        """Start background worker thread"""
        if self.running:
            self.logger.warning('Worker already running')
            return

        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        self.logger.info('Background worker started')

    def stop(self) -> None:
        """Stop background worker"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        self.logger.info('Background worker stopped')

    def _run(self) -> None:
        """Main worker loop"""
        while self.running:
            now = time.time()
            
            for name, task in self.tasks.items():
                if not task['enabled']:
                    continue
                
                # Check if interval elapsed
                if now - task['last_run'] >= task['interval']:
                    try:
                        task['func']()
                        task['runs'] += 1
                        task['last_run'] = now
                    except Exception as e:
                        task['errors'] += 1
                        self.logger.error(f"Task failed: {name}", exception=e)
            
            # Sleep to avoid busy waiting
            time.sleep(1)

    def get_status(self) -> Dict:
        """Get worker status"""
        return {
            'running': self.running,
            'tasks': {
                name: {
                    'interval': task['interval'],
                    'enabled': task['enabled'],
                    'runs': task['runs'],
                    'errors': task['errors']
                }
                for name, task in self.tasks.items()
            }
        }

    def disable_task(self, name: str) -> bool:
        """Disable task"""
        if name in self.tasks:
            self.tasks[name]['enabled'] = False
            self.logger.info(f"Task disabled: {name}")
            return True
        return False

    def enable_task(self, name: str) -> bool:
        """Enable task"""
        if name in self.tasks:
            self.tasks[name]['enabled'] = True
            self.logger.info(f"Task enabled: {name}")
            return True
        return False
