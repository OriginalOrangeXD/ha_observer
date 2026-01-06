"""
HA Log Debugger - Main Flask Application
Monitors Home Assistant addon logs and sends to Claude for AI-powered debugging.
"""

import os
import json
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for

from log_collector import LogCollector
from claude_client import ClaudeDebugger
from storage import DebugRequestStorage

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if os.environ.get('DEBUG_MODE', 'false').lower() == 'true' else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.secret_key = os.urandom(24)

    # Initialize components
    log_collector = LogCollector()
    claude_debugger = ClaudeDebugger()
    storage = DebugRequestStorage()

    # Get ingress path for URL generation
    # Ensure ingress_path ends with a trailing slash if not empty
    ingress_path = os.environ.get('INGRESS_PATH', '')
    if ingress_path and not ingress_path.endswith('/'):
        ingress_path = ingress_path + '/'

    @app.context_processor
    def inject_ingress_path():
        """Make ingress path available to all templates."""
        return {'ingress_path': ingress_path}

    @app.route('/')
    def index():
        """Main dashboard showing available addons and pending requests."""
        addons = log_collector.get_available_addons()
        pending_requests = storage.get_pending_requests()
        completed_requests = storage.get_completed_requests(limit=10)

        return render_template(
            'index.html',
            addons=addons,
            pending_requests=pending_requests,
            completed_requests=completed_requests,
            api_configured=claude_debugger.is_configured()
        )

    @app.route('/addon/<slug>')
    def addon_detail(slug):
        """Show details and logs for a specific addon."""
        addon_info = log_collector.get_addon_info(slug)
        if not addon_info:
            return jsonify({'error': 'Addon not found'}), 404

        lines = int(request.args.get('lines', os.environ.get('LOG_LINES_TO_FETCH', 500)))
        logs = log_collector.get_addon_logs(slug, lines=lines)

        return render_template(
            'addon_detail.html',
            addon=addon_info,
            logs=logs,
            lines=lines
        )

    @app.route('/api/addons')
    def api_list_addons():
        """API endpoint to list all available addons."""
        addons = log_collector.get_available_addons()
        return jsonify(addons)

    @app.route('/api/addon/<slug>/logs')
    def api_get_logs(slug):
        """API endpoint to get logs for a specific addon."""
        lines = int(request.args.get('lines', os.environ.get('LOG_LINES_TO_FETCH', 500)))
        logs = log_collector.get_addon_logs(slug, lines=lines)
        return jsonify({'slug': slug, 'logs': logs})

    @app.route('/api/debug-request', methods=['POST'])
    def create_debug_request():
        """Create a new debug request that requires human approval."""
        data = request.json

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        slug = data.get('addon_slug')
        context = data.get('context', '')
        error_description = data.get('error_description', '')
        lines = int(data.get('lines', os.environ.get('LOG_LINES_TO_FETCH', 500)))

        if not slug:
            return jsonify({'error': 'addon_slug is required'}), 400

        # Fetch logs for the addon
        logs = log_collector.get_addon_logs(slug, lines=lines)
        addon_info = log_collector.get_addon_info(slug)

        if not addon_info:
            return jsonify({'error': 'Addon not found'}), 404

        # Create debug request
        request_id = storage.create_request(
            addon_slug=slug,
            addon_name=addon_info.get('name', slug),
            logs=logs,
            context=context,
            error_description=error_description
        )

        logger.info(f"Created debug request {request_id} for addon {slug}")

        return jsonify({
            'success': True,
            'request_id': request_id,
            'message': 'Debug request created. Awaiting human approval.'
        })

    @app.route('/request/<request_id>')
    def view_request(request_id):
        """View details of a debug request."""
        debug_request = storage.get_request(request_id)
        if not debug_request:
            return jsonify({'error': 'Request not found'}), 404

        return render_template(
            'request_detail.html',
            request=debug_request
        )

    @app.route('/api/request/<request_id>/approve', methods=['POST'])
    def approve_request(request_id):
        """Approve a debug request and send to Claude."""
        debug_request = storage.get_request(request_id)

        if not debug_request:
            return jsonify({'error': 'Request not found'}), 404

        if debug_request['status'] != 'pending':
            return jsonify({'error': 'Request is not pending'}), 400

        if not claude_debugger.is_configured():
            return jsonify({'error': 'Claude API not configured. Please set your Anthropic API key.'}), 400

        # Mark as processing
        storage.update_status(request_id, 'processing')

        try:
            # Send to Claude for analysis
            result = claude_debugger.analyze_logs(
                addon_name=debug_request['addon_name'],
                logs=debug_request['logs'],
                context=debug_request.get('context', ''),
                error_description=debug_request.get('error_description', '')
            )

            # Store the result
            storage.update_result(request_id, result)
            storage.update_status(request_id, 'completed')

            logger.info(f"Debug request {request_id} completed successfully")

            return jsonify({
                'success': True,
                'request_id': request_id,
                'result': result
            })

        except Exception as e:
            logger.error(f"Error processing debug request {request_id}: {e}")
            storage.update_status(request_id, 'failed')
            storage.update_result(request_id, {'error': str(e)})
            return jsonify({'error': str(e)}), 500

    @app.route('/api/request/<request_id>/reject', methods=['POST'])
    def reject_request(request_id):
        """Reject a debug request."""
        debug_request = storage.get_request(request_id)

        if not debug_request:
            return jsonify({'error': 'Request not found'}), 404

        if debug_request['status'] != 'pending':
            return jsonify({'error': 'Request is not pending'}), 400

        storage.update_status(request_id, 'rejected')
        logger.info(f"Debug request {request_id} rejected")

        return jsonify({
            'success': True,
            'request_id': request_id,
            'message': 'Request rejected'
        })

    @app.route('/api/request/<request_id>/delete', methods=['POST', 'DELETE'])
    def delete_request(request_id):
        """Delete a debug request."""
        success = storage.delete_request(request_id)

        if not success:
            return jsonify({'error': 'Request not found'}), 404

        logger.info(f"Debug request {request_id} deleted")

        return jsonify({
            'success': True,
            'message': 'Request deleted'
        })

    @app.route('/settings')
    def settings():
        """Settings page."""
        return render_template(
            'settings.html',
            api_configured=claude_debugger.is_configured(),
            auto_collect_interval=os.environ.get('AUTO_COLLECT_INTERVAL', 300),
            log_lines_to_fetch=os.environ.get('LOG_LINES_TO_FETCH', 500)
        )

    @app.route('/api/health')
    def health():
        """Health check endpoint."""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'api_configured': claude_debugger.is_configured()
        })

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=8099, debug=True)
