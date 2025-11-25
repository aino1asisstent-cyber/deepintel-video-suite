"""
⚙️ CONFIGURATION MANAGEMENT - Single Responsibility: Environment config
"""

import os
from pathlib import Path


class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False

    # API Keys
    POSTHOG_API_KEY = os.environ.get('POSTHOG_API_KEY')
    MOBILE_API_KEY = os.environ.get('MOBILE_API_KEY', 'dev-mobile-key')
    WEB_API_KEY = os.environ.get('WEB_API_KEY', 'dev-web-key')

    # Storage
    DOWNLOAD_DIR = Path(os.environ.get('DOWNLOAD_DIR', '/tmp/downloads'))
    MAX_FILE_SIZE = int(os.environ.get('MAX_FILE_SIZE', 1024 * 1024 * 500))  # 500MB
    LOGS_DIR = Path(os.environ.get('LOGS_DIR', '/tmp/logs'))

    # Rate limiting
    RATE_LIMIT_ENABLED = os.environ.get('RATE_LIMIT_ENABLED', 'true').lower() == 'true'
    RATE_LIMIT_REQUESTS = int(os.environ.get('RATE_LIMIT_REQUESTS', 10))
    RATE_LIMIT_WINDOW = int(os.environ.get('RATE_LIMIT_WINDOW', 60))

    # Create directories
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    RATE_LIMIT_ENABLED = True


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True


# Environment selector
ENV = os.environ.get('FLASK_ENV', 'development')
if ENV == 'production':
    config = ProductionConfig()
elif ENV == 'testing':
    config = TestingConfig()
else:
    config = DevelopmentConfig()
