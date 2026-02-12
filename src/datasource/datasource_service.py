"""Service for configuring datasource nodes in a RAG pipeline.

Corresponds to **Step 2** (Configure Datasource Nodes) of the RAG Pipeline
Development workflow.

API endpoints consumed:
    GET  /rag/pipelines/datasource-plugins
    GET  /auth/plugin/datasource
    POST /auth/plugin/datasource
    GET  /auth/plugin/datasource/list
    GET  /auth/plugin/datasource/{plugin_id}/{provider}
"""

from __future__ import annotations

import logging
from enum import Enum
from typing import Any

from src.client.dify_client import DifyClient

logger = logging.getLogger(__name__)


class DatasourceType(str, Enum):
    """Supported datasource types for RAG pipelines."""

    LOCAL_FILE = "local_file"
    ONLINE_DOCUMENT = "online_document"
    WEBSITE_CRAWL = "website_crawl"
    ONLINE_DRIVE = "online_drive"


class DatasourceService:
    """Manage datasource plugins and their credentials.

    Args:
        client: Authenticated Dify API client.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    def list_datasource_plugins(self) -> list[dict[str, Any]]:
        """List available datasource plugins for RAG pipelines.

        Returns:
            List of datasource plugin descriptors.
        """
        plugins = self._client.get("/rag/pipelines/datasource-plugins")
        logger.info("Found %d datasource plugins", len(plugins))
        return plugins

    def get_credentials(
        self,
        provider: str,
        plugin_id: str,
    ) -> list[dict[str, Any]]:
        """Fetch credential schemas for a datasource provider.

        Args:
            provider: Datasource provider name.
            plugin_id: Plugin identifier.

        Returns:
            List of credential field definitions.
        """
        data = self._client.get(
            "/auth/plugin/datasource",
            params={"provider": provider, "plugin_id": plugin_id},
        )
        return data.get("result", [])

    def update_credentials(
        self,
        provider: str,
        plugin_id: str,
        credentials: dict[str, Any],
        name: str,
    ) -> None:
        """Save or update credentials for a datasource provider.

        Args:
            provider: Datasource provider name.
            plugin_id: Plugin identifier.
            credentials: Key-value credential pairs.
            name: Display name for this credential set.
        """
        self._client.post(
            "/auth/plugin/datasource",
            json={
                "provider": provider,
                "plugin_id": plugin_id,
                "credentials": credentials,
                "name": name,
            },
        )
        logger.info("Updated credentials for %s/%s", provider, plugin_id)

    def list_auth_entries(self) -> list[dict[str, Any]]:
        """List all configured datasource authentication entries.

        Returns:
            List of datasource auth configurations.
        """
        data = self._client.get("/auth/plugin/datasource/list")
        return data.get("result", [])

    def get_provider_credentials(
        self,
        plugin_id: str,
        provider: str,
    ) -> list[dict[str, Any]]:
        """Get stored credentials for a specific plugin provider.

        Args:
            plugin_id: Plugin identifier.
            provider: Provider name.

        Returns:
            List of stored credential entries.
        """
        data = self._client.get(f"/auth/plugin/datasource/{plugin_id}/{provider}")
        return data.get("result", [])
