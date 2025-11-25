"""
🔑 API AUTHENTICATION - Single Responsibility: Key Validation
"""

import os
from functools import wraps
from flask import request, jsonify


class APIAuthenticator:
    """Validates API keys for protected endpoints"""

    def __init__(self):
        self.api_keys = {
            "mobile_app": os.environ.get('MOBILE_API_KEY', 'dev-mobile-key'),
            "web_ui": os.environ.get('WEB_API_KEY', 'dev-web-key'),
            "internal": os.environ.get('INTERNAL_API_KEY', 'dev-internal-key'),
        }

    def validate_api_key(self, api_key: str) -> bool:
        """Check if API key is valid"""
        return api_key in self.api_keys.values()

    def require_api_key(self, f):
        """Decorator for protected endpoints"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            api_key = request.headers.get('X-API-Key')
            if not api_key or not self.validate_api_key(api_key):
                return jsonify({"error": "Invalid or missing API key"}), 401
            return f(*args, **kwargs)
        return decorated_function


# Global instance
authenticator = APIAuthenticator()
