"""
Storage - Manages debug request persistence and state.
"""

import os
import json
import uuid
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class DebugRequestStorage:
    """Manages storage and retrieval of debug requests."""

    def __init__(self, storage_path: str = '/share/ha-log-debugger'):
        """
        Initialize storage.

        Args:
            storage_path: Path to store debug request data
        """
        self.storage_path = Path(storage_path)
        self.requests_file = self.storage_path / 'requests.json'

        # Ensure storage directory exists
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # Load existing requests or initialize empty
        self._requests = self._load_requests()

    def _load_requests(self) -> Dict[str, Dict[str, Any]]:
        """Load requests from disk."""
        if self.requests_file.exists():
            try:
                with open(self.requests_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.error(f"Error loading requests: {e}")
                return {}
        return {}

    def _save_requests(self) -> None:
        """Save requests to disk."""
        try:
            with open(self.requests_file, 'w') as f:
                json.dump(self._requests, f, indent=2, default=str)
        except IOError as e:
            logger.error(f"Error saving requests: {e}")

    def create_request(
        self,
        addon_slug: str,
        addon_name: str,
        logs: str,
        context: str = '',
        error_description: str = ''
    ) -> str:
        """
        Create a new debug request.

        Args:
            addon_slug: Addon identifier
            addon_name: Human-readable addon name
            logs: Log content to analyze
            context: Additional context
            error_description: Description of the issue

        Returns:
            The request ID
        """
        request_id = str(uuid.uuid4())[:8]

        self._requests[request_id] = {
            'id': request_id,
            'addon_slug': addon_slug,
            'addon_name': addon_name,
            'logs': logs,
            'context': context,
            'error_description': error_description,
            'status': 'pending',  # pending, processing, completed, failed, rejected
            'result': None,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }

        self._save_requests()
        logger.info(f"Created debug request {request_id} for {addon_slug}")

        return request_id

    def get_request(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific debug request."""
        return self._requests.get(request_id)

    def get_pending_requests(self) -> List[Dict[str, Any]]:
        """Get all pending debug requests."""
        pending = [
            req for req in self._requests.values()
            if req['status'] == 'pending'
        ]
        # Sort by created_at, newest first
        pending.sort(key=lambda x: x['created_at'], reverse=True)
        return pending

    def get_completed_requests(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get completed debug requests."""
        completed = [
            req for req in self._requests.values()
            if req['status'] in ('completed', 'failed', 'rejected')
        ]
        # Sort by updated_at, newest first
        completed.sort(key=lambda x: x['updated_at'], reverse=True)
        return completed[:limit]

    def get_all_requests(self) -> List[Dict[str, Any]]:
        """Get all debug requests."""
        requests = list(self._requests.values())
        requests.sort(key=lambda x: x['created_at'], reverse=True)
        return requests

    def update_status(self, request_id: str, status: str) -> bool:
        """
        Update the status of a debug request.

        Args:
            request_id: The request ID
            status: New status (pending, processing, completed, failed, rejected)

        Returns:
            True if successful, False if request not found
        """
        if request_id not in self._requests:
            return False

        self._requests[request_id]['status'] = status
        self._requests[request_id]['updated_at'] = datetime.utcnow().isoformat()
        self._save_requests()

        logger.info(f"Updated request {request_id} status to {status}")
        return True

    def update_result(self, request_id: str, result: Dict[str, Any]) -> bool:
        """
        Update the result of a debug request.

        Args:
            request_id: The request ID
            result: The analysis result from Claude

        Returns:
            True if successful, False if request not found
        """
        if request_id not in self._requests:
            return False

        self._requests[request_id]['result'] = result
        self._requests[request_id]['updated_at'] = datetime.utcnow().isoformat()
        self._save_requests()

        return True

    def delete_request(self, request_id: str) -> bool:
        """
        Delete a debug request.

        Args:
            request_id: The request ID

        Returns:
            True if successful, False if request not found
        """
        if request_id not in self._requests:
            return False

        del self._requests[request_id]
        self._save_requests()

        logger.info(f"Deleted request {request_id}")
        return True

    def cleanup_old_requests(self, days: int = 30) -> int:
        """
        Remove requests older than specified days.

        Args:
            days: Number of days to keep requests

        Returns:
            Number of requests removed
        """
        from datetime import timedelta

        cutoff = datetime.utcnow() - timedelta(days=days)
        removed = 0

        requests_to_remove = []
        for request_id, request in self._requests.items():
            try:
                created = datetime.fromisoformat(request['created_at'])
                if created < cutoff:
                    requests_to_remove.append(request_id)
            except (ValueError, KeyError):
                continue

        for request_id in requests_to_remove:
            del self._requests[request_id]
            removed += 1

        if removed > 0:
            self._save_requests()
            logger.info(f"Cleaned up {removed} old requests")

        return removed

    def get_stats(self) -> Dict[str, int]:
        """Get statistics about debug requests."""
        stats = {
            'total': len(self._requests),
            'pending': 0,
            'processing': 0,
            'completed': 0,
            'failed': 0,
            'rejected': 0
        }

        for request in self._requests.values():
            status = request.get('status', 'pending')
            if status in stats:
                stats[status] += 1

        return stats
