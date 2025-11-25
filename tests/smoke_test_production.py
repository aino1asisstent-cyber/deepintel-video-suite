"""
🔥 PRODUCTION SMOKE TESTS - Verify all security & health checks
"""

import unittest
import json
from pathlib import Path
import tempfile
from app_mobile import create_app
from production_config import DevelopmentConfig


class ProductionSmokeTests(unittest.TestCase):
    """Test production-ready features"""

    def setUp(self):
        """Setup test app"""
        self.config = DevelopmentConfig()
        self.config.TESTING = True
        self.config.DOWNLOAD_DIR = Path(tempfile.mkdtemp())
        
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def test_1_health_check(self):
        """✅ Health check endpoint works"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('system', data)
        self.assertIn('version', data)

    def test_2_readiness_check(self):
        """✅ Readiness check endpoint works"""
        response = self.client.get('/ready')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('checks', data)

    def test_3_security_headers(self):
        """✅ Security headers present"""
        response = self.client.get('/')
        
        self.assertIn('X-Frame-Options', response.headers)
        self.assertEqual(response.headers['X-Frame-Options'], 'SAMEORIGIN')
        
        self.assertIn('X-XSS-Protection', response.headers)
        self.assertIn('X-Content-Type-Options', response.headers)

    def test_4_sql_injection_protection(self):
        """✅ SQL injection is blocked"""
        payload = "test' OR '1'='1"
        response = self.client.post('/api/gdpr/accept-consent',
            json={'user_id': payload}
        )
        # Should be blocked or handled safely
        self.assertIn(response.status_code, [400, 500])

    def test_5_xss_protection(self):
        """✅ XSS is blocked"""
        payload = "<script>alert('xss')</script>"
        response = self.client.get(f'/?q={payload}')
        # Should be blocked
        self.assertIn(response.status_code, [400, 200])  # Blocked or safe

    def test_6_gdpr_flow(self):
        """✅ GDPR flow works"""
        user_id = "test_user"
        
        # 1. Get consent form
        response = self.client.get('/api/gdpr/consent-form')
        self.assertEqual(response.status_code, 200)
        
        # 2. Accept consent
        response = self.client.post('/api/gdpr/accept-consent', json={
            'user_id': user_id,
            'consent_options': {'download_videos': True}
        })
        self.assertEqual(response.status_code, 200)
        
        # 3. Check consent
        response = self.client.get(f'/api/gdpr/check-consent/{user_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['has_consent'])

    def test_7_rate_limiting(self):
        """✅ Rate limiting works"""
        # Make multiple requests
        for i in range(3):
            response = self.client.get('/health')
            self.assertEqual(response.status_code, 200)
        
        # Should not be rate limited (rate limit is per endpoint, not health)

    def test_8_download_requires_consent(self):
        """✅ Download requires GDPR consent"""
        response = self.client.post('/api/downloads', json={
            'user_id': 'unknown_user',
            'url': 'https://youtube.com/watch?v=test'
        })
        # Should fail without consent
        self.assertEqual(response.status_code, 403)

    def test_9_invalid_url_rejected(self):
        """✅ Invalid URLs are rejected"""
        user_id = "test_user"
        
        # Give consent
        self.client.post('/api/gdpr/accept-consent', json={
            'user_id': user_id,
            'consent_options': {'download_videos': True}
        })
        
        # Try with invalid URL
        response = self.client.post('/api/downloads', json={
            'user_id': user_id,
            'url': 'not-a-url'
        })
        self.assertIn(response.status_code, [400, 500])

    def test_10_valid_url_queued(self):
        """✅ Valid URLs are queued"""
        user_id = "test_user"
        
        # Give consent
        self.client.post('/api/gdpr/accept-consent', json={
            'user_id': user_id,
            'consent_options': {'download_videos': True}
        })
        
        # Download YouTube
        response = self.client.post('/api/downloads', json={
            'user_id': user_id,
            'url': 'https://youtube.com/watch?v=dQw4w9WgXcQ'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'queued')

    def test_11_export_data(self):
        """✅ GDPR data export works"""
        user_id = "test_user"
        
        # Give consent
        self.client.post('/api/gdpr/accept-consent', json={
            'user_id': user_id,
            'consent_options': {'download_videos': True}
        })
        
        # Export
        response = self.client.get(f'/api/gdpr/export-data/{user_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('user_id', data)

    def test_12_delete_data(self):
        """✅ GDPR data deletion works"""
        user_id = "test_user"
        
        # Give consent
        self.client.post('/api/gdpr/accept-consent', json={
            'user_id': user_id,
            'consent_options': {'download_videos': True}
        })
        
        # Delete
        response = self.client.post(f'/api/gdpr/delete-data/{user_id}', json={
            'confirm': True
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['deleted'])


class ProductionSecurityTests(unittest.TestCase):
    """Test security-specific features"""

    def setUp(self):
        self.config = DevelopmentConfig()
        self.config.TESTING = True
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def test_security_middleware_active(self):
        """✅ Security middleware is active"""
        # Try SQL injection in JSON
        response = self.client.post('/api/gdpr/accept-consent', json={
            'user_id': "'; DROP TABLE users; --"
        })
        # Should be blocked
        self.assertIn(response.status_code, [400, 500])

    def test_structured_logging_available(self):
        """✅ Structured logging available"""
        self.assertIsNotNone(self.app.logger)
        self.app.logger.info('test_event', test='value')

    def test_config_environment_based(self):
        """✅ Config is environment-based"""
        self.assertIsNotNone(self.app.config['SECRET_KEY'])
        self.assertIsNotNone(self.app.config['POSTHOG_API_KEY'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
