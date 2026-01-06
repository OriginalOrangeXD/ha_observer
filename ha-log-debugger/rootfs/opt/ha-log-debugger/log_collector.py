"""
Log Collector - Interfaces with Home Assistant Supervisor API to collect addon logs.
"""

import os
import json
import logging
import requests
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class LogCollector:
    """Collects logs from Home Assistant addons via the Supervisor API."""

    def __init__(self):
        self.supervisor_token = os.environ.get('SUPERVISOR_TOKEN', '')
        self.supervisor_url = 'http://supervisor'
        self.headers = {
            'Authorization': f'Bearer {self.supervisor_token}',
            'Content-Type': 'application/json'
        }

        # Get monitored addons from config
        monitored_str = os.environ.get('MONITORED_ADDONS', '[]')
        try:
            self.monitored_addons = json.loads(monitored_str) if monitored_str else []
        except json.JSONDecodeError:
            self.monitored_addons = []

    def _make_request(self, endpoint: str, method: str = 'GET', data: dict = None) -> Optional[Dict[str, Any]]:
        """Make a request to the Supervisor API."""
        url = f'{self.supervisor_url}{endpoint}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=self.headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, headers=self.headers, json=data, timeout=30)
            else:
                logger.error(f"Unsupported HTTP method: {method}")
                return None

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Supervisor API error: {response.status_code} - {response.text}")
                return None

        except requests.RequestException as e:
            logger.error(f"Request to Supervisor API failed: {e}")
            return None

    def get_available_addons(self) -> List[Dict[str, Any]]:
        """Get list of all installed addons."""
        result = self._make_request('/addons')

        if not result or 'data' not in result:
            logger.warning("Could not fetch addon list from Supervisor")
            return []

        addons = result['data'].get('addons', [])

        # Filter to only installed addons
        installed_addons = [
            {
                'slug': addon['slug'],
                'name': addon['name'],
                'description': addon.get('description', ''),
                'version': addon.get('version', 'Unknown'),
                'state': addon.get('state', 'unknown'),
                'repository': addon.get('repository', ''),
                'icon': addon.get('icon', False),
                'logo': addon.get('logo', False),
                'monitored': addon['slug'] in self.monitored_addons
            }
            for addon in addons
            if addon.get('installed', False)
        ]

        return installed_addons

    def get_addon_info(self, slug: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific addon."""
        result = self._make_request(f'/addons/{slug}/info')

        if not result or 'data' not in result:
            logger.warning(f"Could not fetch info for addon: {slug}")
            return None

        data = result['data']
        return {
            'slug': data.get('slug', slug),
            'name': data.get('name', slug),
            'description': data.get('description', ''),
            'version': data.get('version', 'Unknown'),
            'version_latest': data.get('version_latest', 'Unknown'),
            'state': data.get('state', 'unknown'),
            'repository': data.get('repository', ''),
            'url': data.get('url', ''),
            'arch': data.get('arch', []),
            'machine': data.get('machine', []),
            'homeassistant': data.get('homeassistant', ''),
            'boot': data.get('boot', 'manual'),
            'ingress': data.get('ingress', False),
            'ingress_url': data.get('ingress_url', ''),
            'watchdog': data.get('watchdog', False),
            'auto_update': data.get('auto_update', False)
        }

    def get_addon_logs(self, slug: str, lines: int = 500) -> str:
        """Get logs for a specific addon."""
        url = f'{self.supervisor_url}/addons/{slug}/logs'

        try:
            # Logs endpoint returns plain text, not JSON
            response = requests.get(
                url,
                headers={
                    'Authorization': f'Bearer {self.supervisor_token}',
                    'Accept': 'text/plain'
                },
                timeout=30
            )

            if response.status_code == 200:
                log_text = response.text

                # Limit to requested number of lines
                log_lines = log_text.split('\n')
                if len(log_lines) > lines:
                    log_lines = log_lines[-lines:]

                return '\n'.join(log_lines)
            else:
                logger.error(f"Failed to get logs for {slug}: {response.status_code}")
                return f"Error fetching logs: HTTP {response.status_code}"

        except requests.RequestException as e:
            logger.error(f"Request for addon logs failed: {e}")
            return f"Error fetching logs: {str(e)}"

    def get_supervisor_logs(self, lines: int = 500) -> str:
        """Get Supervisor logs."""
        url = f'{self.supervisor_url}/supervisor/logs'

        try:
            response = requests.get(
                url,
                headers={
                    'Authorization': f'Bearer {self.supervisor_token}',
                    'Accept': 'text/plain'
                },
                timeout=30
            )

            if response.status_code == 200:
                log_text = response.text
                log_lines = log_text.split('\n')
                if len(log_lines) > lines:
                    log_lines = log_lines[-lines:]
                return '\n'.join(log_lines)
            else:
                return f"Error fetching supervisor logs: HTTP {response.status_code}"

        except requests.RequestException as e:
            return f"Error fetching supervisor logs: {str(e)}"

    def get_core_logs(self, lines: int = 500) -> str:
        """Get Home Assistant Core logs."""
        url = f'{self.supervisor_url}/core/logs'

        try:
            response = requests.get(
                url,
                headers={
                    'Authorization': f'Bearer {self.supervisor_token}',
                    'Accept': 'text/plain'
                },
                timeout=30
            )

            if response.status_code == 200:
                log_text = response.text
                log_lines = log_text.split('\n')
                if len(log_lines) > lines:
                    log_lines = log_lines[-lines:]
                return '\n'.join(log_lines)
            else:
                return f"Error fetching core logs: HTTP {response.status_code}"

        except requests.RequestException as e:
            return f"Error fetching core logs: {str(e)}"

    def restart_addon(self, slug: str) -> bool:
        """Restart an addon."""
        result = self._make_request(f'/addons/{slug}/restart', method='POST')
        return result is not None and result.get('result') == 'ok'

    def get_addon_stats(self, slug: str) -> Optional[Dict[str, Any]]:
        """Get resource usage stats for an addon."""
        result = self._make_request(f'/addons/{slug}/stats')

        if not result or 'data' not in result:
            return None

        return result['data']
