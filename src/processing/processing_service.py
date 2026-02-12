"""Service for configuring processing and pre-processing nodes.

Corresponds to **Step 3** (Configure Processing Nodes) and **Step 4**
(Configure Embedding and Indexing) of the RAG Pipeline Development workflow.

API endpoints consumed:
    GET /rag/pipelines/{id}/workflows/draft/processing/parameters
    GET /rag/pipelines/{id}/workflows/published/processing/parameters
    GET /rag/pipelines/{id}/workflows/draft/pre-processing/parameters
    GET /rag/pipelines/{id}/workflows/published/pre-processing/parameters
"""

from __future__ import annotations

import logging
from enum import Enum
from typing import Any

from src.client.dify_client import DifyClient

logger = logging.getLogger(__name__)


class ChunkingMode(str, Enum):
    """Available chunking strategies."""

    TEXT_MODEL = "text_model"
    QA_MODEL = "qa_model"
    HIERARCHICAL_MODEL = "hierarchical_model"


class ProcessingService:
    """Query and configure processing node parameters.

    Args:
        client: Authenticated Dify API client.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    def get_draft_processing_params(
        self,
        pipeline_id: str,
        node_id: str,
    ) -> list[dict[str, Any]]:
        """Fetch configurable variables for a draft processing node.

        Args:
            pipeline_id: Pipeline identifier.
            node_id: Processing node identifier.

        Returns:
            List of ``RAGPipelineVariable`` dicts describing the node's
            configurable parameters (type, label, default, constraints).
        """
        data = self._client.get(
            f"/rag/pipelines/{pipeline_id}/workflows/draft/processing/parameters",
            params={"node_id": node_id},
        )
        variables = data.get("variables", [])
        logger.info(
            "Processing node %s has %d configurable variables",
            node_id,
            len(variables),
        )
        return variables

    def get_published_processing_params(
        self,
        pipeline_id: str,
        node_id: str,
    ) -> list[dict[str, Any]]:
        """Fetch configurable variables for a published processing node.

        Args:
            pipeline_id: Pipeline identifier.
            node_id: Processing node identifier.

        Returns:
            List of ``RAGPipelineVariable`` dicts.
        """
        data = self._client.get(
            f"/rag/pipelines/{pipeline_id}/workflows/published/processing/parameters",
            params={"node_id": node_id},
        )
        return data.get("variables", [])

    def get_draft_preprocessing_params(
        self,
        pipeline_id: str,
        node_id: str,
    ) -> list[dict[str, Any]]:
        """Fetch configurable variables for a draft pre-processing node.

        Args:
            pipeline_id: Pipeline identifier.
            node_id: Pre-processing node identifier.

        Returns:
            List of ``RAGPipelineVariable`` dicts.
        """
        data = self._client.get(
            f"/rag/pipelines/{pipeline_id}/workflows/draft/pre-processing/parameters",
            params={"node_id": node_id},
        )
        return data.get("variables", [])

    def get_published_preprocessing_params(
        self,
        pipeline_id: str,
        node_id: str,
    ) -> list[dict[str, Any]]:
        """Fetch configurable variables for a published pre-processing node.

        Args:
            pipeline_id: Pipeline identifier.
            node_id: Pre-processing node identifier.

        Returns:
            List of ``RAGPipelineVariable`` dicts.
        """
        data = self._client.get(
            f"/rag/pipelines/{pipeline_id}/workflows/published/pre-processing/parameters",
            params={"node_id": node_id},
        )
        return data.get("variables", [])
