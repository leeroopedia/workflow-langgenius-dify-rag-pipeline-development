"""Service for publishing pipelines and exporting DSL.

Corresponds to **Step 6** (Publish and Save as Template) of the RAG Pipeline
Development workflow.

API endpoints consumed:
    POST /rag/pipelines/{id}/customized/publish
    GET  /rag/pipelines/{id}/exports
    POST /rag/pipelines/transform/datasets/{dataset_id}
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient

logger = logging.getLogger(__name__)


class PublishService:
    """Publish pipelines as customized templates and export DSL.

    Args:
        client: Authenticated Dify API client.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    def publish_as_customized(
        self,
        pipeline_id: str,
        name: str,
        icon_info: dict[str, Any],
        description: str = "",
    ) -> dict[str, Any]:
        """Publish a pipeline as a customized reusable template.

        Args:
            pipeline_id: Pipeline identifier.
            name: Template display name.
            icon_info: Icon specification dict.
            description: Optional description.

        Returns:
            Published template response.
        """
        payload: dict[str, Any] = {
            "name": name,
            "icon_info": icon_info,
            "description": description,
        }
        logger.info("Publishing pipeline %s as template '%s'", pipeline_id, name)
        return self._client.post(
            f"/rag/pipelines/{pipeline_id}/customized/publish",
            json=payload,
        )

    def export_dsl(
        self,
        pipeline_id: str,
        include_secrets: bool = False,
    ) -> str:
        """Export a pipeline definition as DSL (YAML).

        Args:
            pipeline_id: Pipeline identifier.
            include_secrets: Whether to include credential values in the
                export.

        Returns:
            YAML string of the pipeline DSL.
        """
        data = self._client.get(
            f"/rag/pipelines/{pipeline_id}/exports",
            params={"include_secret": str(include_secrets).lower()},
        )
        dsl = data.get("data", "")
        logger.info(
            "Exported DSL for pipeline %s (%d chars, secrets=%s)",
            pipeline_id,
            len(dsl),
            include_secrets,
        )
        return dsl

    def convert_dataset_to_pipeline(self, dataset_id: str) -> dict[str, Any]:
        """Convert an existing dataset to use a RAG pipeline.

        Args:
            dataset_id: Dataset identifier to convert.

        Returns:
            Conversion result with ``pipeline_id``, ``dataset_id``,
            ``status``.
        """
        data = self._client.post(f"/rag/pipelines/transform/datasets/{dataset_id}")
        logger.info(
            "Dataset %s conversion status: %s",
            dataset_id,
            data.get("status", "unknown"),
        )
        return data
