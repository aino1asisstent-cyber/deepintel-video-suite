"""
🔐 SECURITY MIDDLEWARE - Flask Security Layer
Single Responsibility: Input validation & injection protection
"""

from flask import request, jsonify
import re
from typing import Tuple


class SecurityMiddleware:
    """Validates all incoming requests for security threats"""

    @staticmethod
    def init_app(app) -> None:
        """Register security checks before each request"""
        @app.before_request
        def validate_request():
            # Check POST/PUT data for SQL injection
            if request.method in ['POST', 'PUT']:
                data = request.get_json(silent=True) or request.form.to_dict()
                for key, value in data.items():
                    if isinstance(value, str):
                        if SecurityMiddleware.has_sql_injection(value):
                            return jsonify({"error": "SQL injection detected"}), 400

            # Check query parameters for XSS
            if request.args:
                for value in request.args.values():
                    if SecurityMiddleware.has_xss(value):
                        return jsonify({"error": "XSS attempt detected"}), 400

            return None

    @staticmethod
    def has_sql_injection(input_str: str) -> bool:
        """Detect SQL injection patterns"""
        patterns = [
            r"(\%27)|(\')|(\-\-)|(\%23)|(#)",
            r"((\%3D)|(=))[^\n]*((\%27)|(\')|(\-\-)|(\%3B)|(;))",
            r"(UNION.*SELECT|DROP.*TABLE|DELETE.*FROM)",
        ]
        return any(re.search(pattern, input_str, re.IGNORECASE) for pattern in patterns)

    @staticmethod
    def has_xss(input_str: str) -> bool:
        """Detect XSS patterns"""
        patterns = [
            r"<script>",
            r"javascript:",
            r"onload=",
            r"onerror=",
            r"eval\s*\(",
            r"<iframe",
            r"<object",
        ]
        return any(re.search(pattern, input_str, re.IGNORECASE) for pattern in patterns)

    @staticmethod
    def add_security_headers(response):
        """Add security headers to responses"""
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response
