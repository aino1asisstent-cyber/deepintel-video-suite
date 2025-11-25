"""
🚀 WSGI Application - Entry point for production servers
Single Responsibility: Application factory
"""

import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app_mobile import create_app
from production_config import config

app = create_app(config)

if __name__ == "__main__":
    app.run()
