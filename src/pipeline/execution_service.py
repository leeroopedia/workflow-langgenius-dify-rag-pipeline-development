"""Service for testing and running RAG pipeline executions.

Corresponds to **Step 5** (Test Pipeline Execution) of the RAG Pipeline
Development workflow.

API endpoints consumed:
    GET  /rag/pipelines/{id}/workflows/publish
    POST /rag/pipelines/{id}/workflows/published/run
    POST /rag/pipelines/{id}/workflows/draft/datasource/variables-inspect
    GET  /datasets/{id}/documents/{id}/pipeline-execution-log
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient

logger = logging.getLogger(__name__)


class ExecutionService:
    """Run and test RAG pipeline executions.

    Args:
        client: Authenticated Dify API client.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    def get_published_pipeline_info(self, pipeline_id: str) -> dict[str, Any]:
        """Fetch the published pipeline graph and metadata.

        Args:
            pipeline_id: Pipeline identifier.

        Returns:
            Published pipeline info including ``graph``, ``version``,
            ``environment_variables``, and ``rag_pipeline_variables``.
        """
        data = self._client.get(f"/rag/pipelines/{pipeline_id}/workflows/publish")
        logger.info(
            "Published pipeline %s version=%s",
            pipeline_id,
            data.get("version", "unknown"),
        )
        return data

    def run_pipeline(
        self,
        pipeline_id: str,
        inputs: dict[str, Any],
        start_node_id: str,
        datasource_type: str,
        datasource_info_list: list[dict[str, Any]],
        is_preview: bool = True,
        original_document_id: str | None = None,
    ) -> dict[str, Any]:
        """Execute a published pipeline.

        When ``is_preview`` is True, the run returns indexing estimates
        without actually processing documents.  Set to False for a full
        production run that creates dataset documents.

        Args:
            pipeline_id: Pipeline identifier.
            inputs: Input values keyed by variable name.
            start_node_id: Node to start execution from.
            datasource_type: One of ``local_file``, ``online_document``,
                ``website_crawl``, ``online_drive``.
            datasource_info_list: List of datasource descriptors.
            is_preview: If True, run in preview/estimate mode.
            original_document_id: Optional ID of an existing document to
                re-process.

        Returns:
            Preview mode: dict with ``data.outputs`` containing
            ``FileIndexingEstimateResponse``.
            Full run: dict with ``batch``, ``dataset``, ``documents``.
        """
        payload: dict[str, Any] = {
            "inputs": inputs,
            "start_node_id": start_node_id,
            "datasource_type": datasource_type,
            "datasource_info_list": datasource_info_list,
            "is_preview": is_preview,
            "response_mode": "blocking",
        }
        if original_document_id:
            payload["original_document_id"] = original_document_id

        mode_label = "preview" if is_preview else "full"
        logger.info("Running pipeline %s in %s mode", pipeline_id, mode_label)

        data = self._client.post(
            f"/rag/pipelines/{pipeline_id}/workflows/published/run",
            json=payload,
        )

        if is_preview:
            status = data.get("data", {}).get("status", "unknown")
            logger.info("Preview run status: %s", status)
        else:
            doc_count = len(data.get("documents", []))
            logger.info("Full run created %d documents", doc_count)

        return data

    def inspect_datasource_variables(
        self,
        pipeline_id: str,
        start_node_id: str,
        start_node_title: str,
        datasource_type: str,
        datasource_info: dict[str, Any],
    ) -> dict[str, Any]:
        """Inspect datasource node output variables (single-run test).

        Args:
            pipeline_id: Pipeline identifier.
            start_node_id: Datasource node ID.
            start_node_title: Display title of the node.
            datasource_type: Datasource type string.
            datasource_info: Datasource-specific configuration.

        Returns:
            Node run result with output variables.
        """
        payload = {
            "start_node_id": start_node_id,
            "start_node_title": start_node_title,
            "datasource_type": datasource_type,
            "datasource_info": datasource_info,
        }
        return self._client.post(
            f"/rag/pipelines/{pipeline_id}/workflows/draft/datasource/variables-inspect",
            json=payload,
        )

    def get_execution_log(
        self,
        dataset_id: str,
        document_id: str,
    ) -> dict[str, Any]:
        """Fetch the pipeline execution log for a processed document.

        Args:
            dataset_id: Dataset (knowledge base) identifier.
            document_id: Document identifier.

        Returns:
            Execution log with ``datasource_info``, ``datasource_type``,
            ``input_data``, and ``datasource_node_id``.
        """
        return self._client.get(
            f"/datasets/{dataset_id}/documents/{document_id}/pipeline-execution-log",
        )
