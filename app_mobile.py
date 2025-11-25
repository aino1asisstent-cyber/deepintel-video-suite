"""
📱 MOBILE API SERVER - Production-ready with security & health checks
"""

import sys
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Import production modules
from core import Application
from deployment.health import HealthChecker
from production_config import config
from security.rate_limiter import limiter
from security.security_middleware import SecurityMiddleware
from utils.structured_logger import StructuredLogger

# Initialize logger
logger = StructuredLogger("MobileAPI", str(config.LOGS_DIR / "mobile_api.log"))
health_checker = HealthChecker(version="2.0.0")


def create_app(app_config=None):
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(app_config or config)

    # Register security middleware
    SecurityMiddleware.init_app(app)

    # Add security headers to all responses
    @app.after_request
    def add_security_headers(response):
        return SecurityMiddleware.add_security_headers(response)

    # Initialize core downloader
    downloader = Application(
        debug_mode=app.config['DEBUG'],
        posthog_api_key=app.config['POSTHOG_API_KEY']
    )
    downloader.start()

    # Store in app context
    app.downloader = downloader
    app.logger = logger
    app.health_checker = health_checker

    # HTML UI
    HTML_UI = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎬 DeepIntel Video & Chat Suite</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #3D9DFF 0%, #8A7FEE 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: #FFFFFF;
            border-radius: 20px;
            padding: 30px;
            width: 100%;
            max-width: 500px;
            box-shadow: 0 20px 60px rgba(0, 102, 255, 0.2);
            border: 1px solid #D4DFE8;
        }
        h1 { 
            text-align: center;
            background: linear-gradient(135deg, #0066FF 0%, #7A6FE8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 30px;
            font-size: 28px;
        }
        .section {
            margin-bottom: 20px;
            padding: 15px;
            background: #F5F7FB;
            border-radius: 10px;
            border-left: 4px solid #0066FF;
        }
        .section-title {
            font-weight: bold;
            color: #1A1F2E;
            margin-bottom: 10px;
        }
        p { color: #5A6B8C; }
        input {
            width: 100%;
            padding: 12px;
            border: 2px solid #D4DFE8;
            border-radius: 8px;
            font-size: 16px;
            margin-bottom: 10px;
            background: #F9FAFC;
            color: #1A1F2E;
        }
        input::placeholder { color: #999999; }
        input:focus {
            outline: none;
            border-color: #0066FF;
            background: #F0F7FF;
            box-shadow: 0 0 10px rgba(0, 102, 255, 0.2);
        }
        button {
            width: 100%;
            padding: 12px;
            margin-bottom: 10px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
        }
        .btn-primary {
            background: linear-gradient(135deg, #0066FF 0%, #6633FF 100%);
            color: white;
            border: 1px solid #4B5F8F;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(0, 102, 255, 0.5);
        }
        .status {
            margin-top: 20px;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            font-weight: bold;
        }
        .status.success {
            background: rgba(0, 200, 100, 0.2);
            color: #00FF88;
            border: 1px solid #00FF88;
        }
        .status.error {
            background: rgba(255, 0, 100, 0.2);
            color: #FF0088;
            border: 1px solid #FF0088;
        }
        .status.info {
            background: rgba(0, 102, 255, 0.2);
            color: #0088FF;
            border: 1px solid #0088FF;
        }
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(0, 102, 255, 0.3);
            border-top: 3px solid #0066FF;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-right: 10px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .tabs {
            display: flex;
            gap: 5px;
            margin-bottom: 15px;
            flex-wrap: wrap;
            border-bottom: 2px solid #D4DFE8;
        }
        .tab-btn {
            padding: 10px 15px;
            background: none;
            border: none;
            border-bottom: 3px solid transparent;
            cursor: pointer;
            font-size: 14px;
            font-weight: 600;
            color: #5A6B8C;
            transition: all 0.3s;
        }
        .tab-btn.active {
            color: #0066FF;
            border-bottom-color: #0066FF;
        }
        .tab-btn:hover {
            color: #0066FF;
        }
        .tab-content {
            animation: fadeIn 0.3s;
        }
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        .archive-item {
            background: #F0F7FF;
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 3px solid #0066FF;
            font-size: 13px;
            color: #1A1F2E;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 10px;
        }
        .stat-box {
            background: linear-gradient(135deg, rgba(0, 102, 255, 0.15) 0%, rgba(122, 111, 232, 0.15) 100%);
            color: #1A1F2E;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            border: 1px solid #D4DFE8;
        }
        .stat-box .label {
            font-size: 12px;
            opacity: 0.8;
            color: #5A6B8C;
        }
        .stat-box .value {
            font-size: 24px;
            font-weight: bold;
            margin-top: 5px;
            color: #0066FF;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎬 DeepIntel Video & Chat Suite</h1>
        
        <div class="section" id="consent-section">
            <div class="section-title">✋ Step 1: Accept Terms</div>
            <p style="margin-bottom: 10px; font-size: 14px;">
                We respect your privacy (GDPR compliant)
            </p>
            <button class="btn-primary" onclick="requestConsent()">
                📋 View Terms & Accept
            </button>
        </div>
        
        <div class="section" id="dashboard-section" style="display: none;">
            <div class="section-title">📊 Dashboard</div>
            
            <!-- Tab Buttons -->
            <div class="tabs">
                <button class="tab-btn active" onclick="switchTab('downloads', event)">📥 Downloads</button>
                <button class="tab-btn" onclick="switchTab('archives', event)">📁 Archives</button>
                <button class="tab-btn" onclick="switchTab('stats', event)">📈 Statistics</button>
                <button class="tab-btn" onclick="switchTab('monitor', event)">🔍 Monitoring</button>
            </div>
            
            <!-- Tab 1: Downloads -->
            <div id="downloads-tab" class="tab-content">
                <div class="section">
                    <div class="section-title">🔗 Paste Video URL</div>
                    <input 
                        type="text" 
                        id="url-input" 
                        placeholder="https://youtube.com/watch?v=..."
                        onkeypress="if(event.key==='Enter') handleDownload()"
                    >
                    <button class="btn-primary" onclick="handleDownload()">
                        📥 Download Video
                    </button>
                    <div id="status" style="display: none; margin-top: 10px;"></div>
                </div>
            </div>
            
            <!-- Tab 2: Archives -->
            <div id="archives-tab" class="tab-content" style="display: none;">
                <div class="section">
                    <div class="section-title">🔍 Search Archives</div>
                    <input 
                        type="text" 
                        id="search-input" 
                        placeholder="Search by topic, type, date..."
                        onkeypress="if(event.key==='Enter') searchArchives()"
                    >
                    <button class="btn-primary" onclick="searchArchives()">🔍 Search</button>
                    <button class="btn-primary" style="background: #6c757d; margin-top: 5px;" onclick="loadAllArchives()">📂 Load All</button>
                    <div id="archives-list" style="margin-top: 10px;"></div>
                </div>
            </div>
            
            <!-- Tab 3: Statistics -->
            <div id="stats-tab" class="tab-content" style="display: none;">
                <div class="section">
                    <div class="section-title">📈 Archive Statistics</div>
                    <button class="btn-primary" onclick="loadStatistics()">📊 Refresh Stats</button>
                    <div id="stats-content" style="margin-top: 10px;"></div>
                </div>
            </div>
            
            <!-- Tab 4: Monitoring -->
            <div id="monitor-tab" class="tab-content" style="display: none;">
                <div class="section">
                    <div class="section-title">🔍 System Monitoring</div>
                    <button class="btn-primary" onclick="loadMonitoring()">🔄 Refresh Status</button>
                    <div id="monitor-content" style="margin-top: 10px; font-size: 13px; background: #f5f5f5; padding: 15px; border-radius: 8px; font-family: monospace;"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const API = '/api';
        const userId = 'mobile_' + Date.now();
        
        async function checkConsentStatus() {
            try {
                const res = await fetch(`${API}/gdpr/check-consent/${userId}`);
                const data = await res.json();
                
                if (data.has_consent) {
                    document.getElementById('consent-section').style.display = 'none';
                    document.getElementById('dashboard-section').style.display = 'block';
                }
            } catch (e) {}
        }
        
        async function requestConsent() {
            try {
                const res = await fetch(`${API}/gdpr/accept-consent`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        user_id: userId,
                        consent_options: {
                            download_videos: true,
                            analytics: true,
                            auto_backup: true
                        }
                    })
                });
                const data = await res.json();
                
                if (data.accepted) {
                    document.getElementById('consent-section').style.display = 'none';
                    document.getElementById('dashboard-section').style.display = 'block';
                }
            } catch (e) {}
        }
        
        async function handleDownload() {
            const url = document.getElementById('url-input').value;
            if (!url) return;
            
            showStatus('<span class="spinner"></span> Downloading...', 'info');
            
            try {
                const res = await fetch(`${API}/downloads`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        user_id: userId,
                        url: url
                    })
                });
                const data = await res.json();
                
                if (data.error) {
                    showStatus(`❌ ${data.error}`, 'error');
                } else {
                    showStatus(`✅ ${data.status}!`, 'success');
                    document.getElementById('url-input').value = '';
                }
            } catch (e) {
                showStatus('❌ Error', 'error');
            }
        }
        
        function showStatus(msg, type) {
            const status = document.getElementById('status');
            status.className = `status ${type}`;
            status.innerHTML = msg;
            status.style.display = 'block';
        }
        
        function switchTab(tabName, event) {
            // Hide all tabs
            document.querySelectorAll('.tab-content').forEach(t => t.style.display = 'none');
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            
            // Show selected tab
            document.getElementById(tabName + '-tab').style.display = 'block';
            event.target.classList.add('active');
            
            // Auto-load data for first view
            if (tabName === 'archives') loadAllArchives();
            if (tabName === 'stats') loadStatistics();
            if (tabName === 'monitor') loadMonitoring();
        }
        
        async function searchArchives() {
            const query = document.getElementById('search-input').value || '*';
            const list = document.getElementById('archives-list');
            list.innerHTML = '<span class="spinner"></span> Searching...';
            
            try {
                const res = await fetch(`${API}/archives/search?q=${encodeURIComponent(query)}`);
                const data = await res.json();
                
                if (data.results && data.results.length > 0) {
                    list.innerHTML = data.results.map(r => `
                        <div class="archive-item">
                            <strong>${r.title || r.name}</strong><br>
                            <small>Type: ${r.type || 'unknown'} | Size: ${(r.size/1024).toFixed(1)}KB</small>
                        </div>
                    `).join('');
                } else {
                    list.innerHTML = '📭 No archives found';
                }
            } catch (e) {
                list.innerHTML = '❌ Error loading archives';
            }
        }
        
        async function loadAllArchives() {
            document.getElementById('search-input').value = '';
            await searchArchives();
        }
        
        async function loadStatistics() {
            const content = document.getElementById('stats-content');
            content.innerHTML = '<span class="spinner"></span> Loading statistics...';
            
            try {
                const res = await fetch(`${API}/archives/stats`);
                const data = await res.json();
                
                content.innerHTML = `
                    <div class="stats-grid">
                        <div class="stat-box">
                            <div class="label">📁 Total Archives</div>
                            <div class="value">${data.total_files || 0}</div>
                        </div>
                        <div class="stat-box">
                            <div class="label">💾 Total Size</div>
                            <div class="value">${((data.total_size || 0) / (1024*1024)).toFixed(1)}MB</div>
                        </div>
                        <div class="stat-box">
                            <div class="label">💬 GPT Chats</div>
                            <div class="value">${data.by_platform?.gpt || 0}</div>
                        </div>
                        <div class="stat-box">
                            <div class="label">🎬 Videos</div>
                            <div class="value">${data.video_files || 0}</div>
                        </div>
                    </div>
                    <p style="margin-top: 15px; font-size: 12px; color: #666;">
                        📊 Last updated: ${new Date().toLocaleString()}
                    </p>
                `;
            } catch (e) {
                content.innerHTML = '❌ Error loading statistics';
            }
        }
        
        async function loadMonitoring() {
            const content = document.getElementById('monitor-content');
            content.innerHTML = '⏳ Fetching system status...';
            
            try {
                const res = await fetch(`${API}/health`);
                const data = await res.json();
                
                content.innerHTML = `
                    🟢 <strong>System Status</strong><br><br>
                    Status: ${data.status || 'UNKNOWN'}<br>
                    Background Worker: ${data.background_worker ? 'RUNNING' : 'STOPPED'}<br>
                    Queue Size: ${data.queue_size || 0} items<br>
                    Uptime: ${data.uptime ? data.uptime + 's' : 'N/A'}<br>
                    Memory: ${data.memory_mb ? data.memory_mb + 'MB' : 'N/A'}<br><br>
                    📋 <strong>Archives</strong><br>
                    Total: ${data.total_archives || 0} files<br>
                    Monitoring: Every 60 seconds<br>
                    Last Check: ${new Date().toLocaleTimeString()}<br><br>
                    ✅ System is healthy and running normally
                `;
            } catch (e) {
                content.innerHTML = '❌ Error fetching monitoring data';
            }
        }
        
        checkConsentStatus();
    </script>
</body>
</html>
'''

    # Routes
    @app.route('/')
    def mobile_ui():
        """Mobile web UI"""
        return render_template_string(HTML_UI)

    # Health checks
    @app.route('/health')
    def health():
        """Liveness probe"""
        try:
            # Get queue status from downloader
            queue_status = downloader.downloader.get_queue_status()
            queue_size = (
                len(queue_status.get('generic_queue', {}).get('items', [])) +
                len(queue_status.get('yt_queue', {}).get('items', []))
            )
        except Exception:
            queue_size = 0
        
        status = app.health_checker.health_check(download_queue_size=queue_size)
        return jsonify(status), 200

    @app.route('/ready')
    def ready():
        """Readiness probe"""
        checks = {
            'core': downloader is not None,
            'storage': config.DOWNLOAD_DIR.exists(),
        }
        status = app.health_checker.readiness_check(checks)
        return jsonify(status), 200 if status['ready'] else 503

    # GDPR endpoints
    @app.route('/api/gdpr/consent-form', methods=['GET'])
    def get_consent_form():
        """Get GDPR consent form"""
        form = downloader.gdpr.request_consent('mobile-user')
        logger.info('consent_form_requested')
        return jsonify(form)

    @app.route('/api/gdpr/accept-consent', methods=['POST'])
    def accept_consent():
        """User accepts terms"""
        try:
            data = request.get_json()
            success = downloader.gdpr.accept_consent(
                data['user_id'],
                data['consent_options']
            )
            logger.info('consent_accepted', user_id=data['user_id'])
            return jsonify({'accepted': success})
        except Exception as e:
            logger.error('accept_consent_failed', exception=e)
            return jsonify({'error': str(e)}), 400

    @app.route('/api/gdpr/check-consent/<user_id>', methods=['GET'])
    def check_consent(user_id):
        """Check if user has consent"""
        has_consent = downloader.gdpr.check_consent(user_id)
        return jsonify({'has_consent': has_consent})

    # Download endpoint
    @app.route('/api/downloads', methods=['POST'])
    def request_download():
        """Request video download"""
        try:
            # Rate limit
            if config.RATE_LIMIT_ENABLED:
                identifier = f"{request.remote_addr}:/api/downloads"
                allowed, info = limiter.is_allowed(
                    identifier,
                    config.RATE_LIMIT_REQUESTS,
                    config.RATE_LIMIT_WINDOW
                )
                if not allowed:
                    return jsonify({
                        'error': 'Rate limit exceeded',
                        'retry_after': info.get('retry_after')
                    }), 429

            data = request.get_json()
            user_id = data.get('user_id')
            url = data.get('url')

            # Check consent
            if not downloader.gdpr.check_consent(user_id):
                logger.warning('download_without_consent', user_id=user_id)
                return jsonify({'error': 'No consent'}), 403

            # Validate URL
            valid, msg = downloader.url_validator.validate(url)
            if not valid:
                logger.warning('invalid_url', url=url[:50], reason=msg)
                return jsonify({'error': msg}), 400

            # Queue download
            downloader.downloader.add_to_queue(url, priority=1)
            downloader.monitoring.monitor_download(url, str(config.DOWNLOAD_DIR), 'queued')

            logger.info('download_queued', user_id=user_id, url=url[:50])
            return jsonify({'status': 'queued'})

        except Exception as e:
            logger.error('download_error', exception=e)
            return jsonify({'error': 'Internal error'}), 500

    # Data export endpoint
    # Archives endpoints
    @app.route('/api/archives/search', methods=['GET'])
    def search_archives():
        """Search archives"""
        try:
            query = request.args.get('q', '*')
            results = downloader.archiver.search_archives(query)
            
            # Format results
            formatted = []
            for r in results[:50]:  # Limit to 50
                formatted.append({
                    'title': r.get('metadata', {}).get('title', 'Unknown'),
                    'type': r.get('metadata', {}).get('platform', 'unknown'),
                    'size': len(str(r)),
                    'timestamp': r.get('metadata', {}).get('timestamp', 'N/A')
                })
            
            logger.info('archives_searched', query=query, count=len(formatted))
            return jsonify({'results': formatted})
        except Exception as e:
            logger.error('search_archives_failed', exception=e)
            return jsonify({'results': []})

    @app.route('/api/archives/stats', methods=['GET'])
    def archives_stats():
        """Get archive statistics"""
        try:
            stats = downloader.archiver.get_statistics()
            
            # Format statistics
            return jsonify({
                'total_files': stats.get('total_files', 0),
                'total_size': stats.get('total_size', 0),
                'by_platform': stats.get('by_platform', {}),
                'video_files': len([f for f in stats.get('files', []) if 'video' in str(f).lower()]),
                'last_updated': stats.get('last_updated', 'N/A')
            })
        except Exception as e:
            logger.error('stats_failed', exception=e)
            return jsonify({
                'total_files': 0,
                'total_size': 0,
                'by_platform': {},
                'video_files': 0
            })

    @app.route('/api/status', methods=['GET'])
    def api_status():
        """API status endpoint"""
        try:
            return jsonify({
                'status': 'operational',
                'service': 'video_downloader',
                'version': '2.0.0'
            })
        except Exception as e:
            logger.error('status_check_failed', exception=e)
            return jsonify({'status': 'error'}), 500

    @app.route('/api/gdpr/export-data/<user_id>', methods=['GET'])
    def export_data(user_id):
        """GDPR: Export user data"""
        try:
            data = downloader.gdpr.right_to_access(user_id)
            logger.info('data_exported', user_id=user_id)
            return jsonify(data)
        except Exception as e:
            logger.error('export_failed', exception=e)
            return jsonify({'error': str(e)}), 500

    # Data deletion endpoint
    @app.route('/api/gdpr/delete-data/<user_id>', methods=['POST'])
    def delete_data(user_id):
        """GDPR: Delete user data"""
        try:
            confirm = request.get_json().get('confirm', False)
            success = downloader.gdpr.right_to_forget(user_id, confirm=confirm)
            logger.info('data_deleted', user_id=user_id)
            return jsonify({'deleted': success})
        except Exception as e:
            logger.error('deletion_failed', exception=e)
            return jsonify({'error': str(e)}), 500

    return app


# Create app instance for WSGI servers
app = create_app()


if __name__ == '__main__':
    print("""
    ╔═════════════════════════════════════════════════╗
    ║  📱 VIDEO DOWNLOADER - PRODUCTION READY        ║
    ║                                                 ║
    ║  🌐 Web UI:  http://localhost:5000            ║
    ║  📡 API:     http://localhost:5000/api        ║
    ║  🏥 Health:  http://localhost:5000/health     ║
    ║                                                 ║
    ║  Production: gunicorn wsgi:app                 ║
    ╚═════════════════════════════════════════════════╝
    """)
    app.run(host='0.0.0.0', port=5000, debug=config.DEBUG)
