"""Tests for the Dify API client."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.dify_client import DifyAPIError, DifyClient


def test_client_url_construction() -> None:
    client = DifyClient(base_url="http://example.com/v1/", api_key="test")
    assert client._url("/foo") == "http://example.com/v1/foo"


def test_client_url_no_trailing_slash() -> None:
    client = DifyClient(base_url="http://example.com/v1", api_key="test")
    assert client._url("/bar") == "http://example.com/v1/bar"


def test_client_repr() -> None:
    client = DifyClient(base_url="http://example.com/v1", api_key="test")
    assert "example.com" in repr(client)


def test_handle_response_error() -> None:
    client = DifyClient(base_url="http://example.com/v1", api_key="test")
    mock_resp = MagicMock()
    mock_resp.ok = False
    mock_resp.status_code = 401
    mock_resp.json.return_value = {"message": "Unauthorized"}

    with pytest.raises(DifyAPIError) as exc_info:
        client._handle_response(mock_resp)
    assert exc_info.value.status_code == 401
    assert "Unauthorized" in str(exc_info.value)


def test_handle_response_204() -> None:
    client = DifyClient(base_url="http://example.com/v1", api_key="test")
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.status_code = 204

    assert client._handle_response(mock_resp) is None


def test_handle_response_json() -> None:
    client = DifyClient(base_url="http://example.com/v1", api_key="test")
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"result": "ok"}

    assert client._handle_response(mock_resp) == {"result": "ok"}
