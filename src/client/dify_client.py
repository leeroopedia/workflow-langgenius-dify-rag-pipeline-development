"""Low-level HTTP client for communicating with the Dify API.

Wraps ``requests.Session`` with authentication, base-URL handling,
and consistent error reporting used by every higher-level service module.
"""

from __future__ import annotations

import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)


class DifyAPIError(Exception):
    """Raised when the Dify API returns a non-2xx response."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Dify API error {status_code}: {detail}")


class DifyClient:
    """Thin wrapper around the Dify REST API.

    Args:
        base_url: Root URL of the Dify instance (e.g. ``http://localhost/v1``).
        api_key: API key used in the ``Authorization`` header.
        timeout: Default request timeout in seconds.
    """

    def __init__(self, base_url: str, api_key: str, timeout: int = 60) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    # ------------------------------------------------------------------
    # Core HTTP helpers
    # ------------------------------------------------------------------

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    def _handle_response(self, resp: requests.Response) -> Any:
        if not resp.ok:
            try:
                detail = resp.json().get("message", resp.text)
            except Exception:
                detail = resp.text
            raise DifyAPIError(resp.status_code, detail)
        if resp.status_code == 204:
            return None
        return resp.json()

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Send a GET request."""
        logger.debug("GET %s params=%s", path, params)
        resp = self._session.get(self._url(path), params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def post(self, path: str, json: dict[str, Any] | None = None) -> Any:
        """Send a POST request."""
        logger.debug("POST %s", path)
        resp = self._session.post(self._url(path), json=json, timeout=self.timeout)
        return self._handle_response(resp)

    def patch(self, path: str, json: dict[str, Any] | None = None) -> Any:
        """Send a PATCH request."""
        logger.debug("PATCH %s", path)
        resp = self._session.patch(self._url(path), json=json, timeout=self.timeout)
        return self._handle_response(resp)

    def delete(self, path: str) -> Any:
        """Send a DELETE request."""
        logger.debug("DELETE %s", path)
        resp = self._session.delete(self._url(path), timeout=self.timeout)
        return self._handle_response(resp)

    def __repr__(self) -> str:
        return f"DifyClient(base_url={self.base_url!r})"
