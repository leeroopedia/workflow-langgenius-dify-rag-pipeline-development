"""Service for browsing, selecting, and managing RAG pipeline templates.

Corresponds to **Step 1** (Select Pipeline Template) and **Step 6** (Publish
and Save as Template) of the RAG Pipeline Development workflow.

API endpoints consumed:
    GET  /rag/pipeline/templates
    GET  /rag/pipeline/templates/{template_id}
    PATCH /rag/pipeline/customized/templates/{template_id}
    DELETE /rag/pipeline/customized/templates/{template_id}
    POST /rag/pipeline/customized/templates/{template_id}  (export DSL)
    POST /rag/pipelines/imports
    POST /rag/pipelines/imports/{import_id}/confirm
"""

from __future__ import annotations

import logging
from typing import Any

from src.client.dify_client import DifyClient

logger = logging.getLogger(__name__)


class TemplateService:
    """Manage RAG pipeline templates.

    Args:
        client: Authenticated Dify API client.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    # ------------------------------------------------------------------
    # List & fetch
    # ------------------------------------------------------------------

    def list_templates(
        self,
        template_type: str = "built-in",
        language: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return available pipeline templates.

        Args:
            template_type: ``"built-in"`` or ``"customized"``.
            language: Optional language filter (e.g. ``"en-US"``).

        Returns:
            List of template summary dicts with ``id``, ``name``,
            ``description``, ``chunk_structure``, etc.
        """
        params: dict[str, Any] = {"type": template_type}
        if language:
            params["language"] = language

        data = self._client.get("/rag/pipeline/templates", params=params)
        templates = data.get("pipeline_templates", [])
        logger.info("Found %d %s templates", len(templates), template_type)
        return templates

    def get_template(
        self,
        template_id: str,
        template_type: str = "built-in",
    ) -> dict[str, Any]:
        """Fetch full template details including the node graph.

        Args:
            template_id: Template identifier.
            template_type: ``"built-in"`` or ``"customized"``.

        Returns:
            Template dict with ``graph`` (nodes, edges, viewport),
            ``export_data`` (DSL YAML), and metadata fields.
        """
        data = self._client.get(
            f"/rag/pipeline/templates/{template_id}",
            params={"type": template_type},
        )
        logger.info("Loaded template %s (%s)", data.get("name"), template_id)
        return data

    # ------------------------------------------------------------------
    # Customized template management
    # ------------------------------------------------------------------

    def update_template_info(
        self,
        template_id: str,
        name: str,
        icon_info: dict[str, Any],
        description: str = "",
    ) -> dict[str, Any]:
        """Update metadata of a customized template.

        Args:
            template_id: Customized template ID.
            name: New display name.
            icon_info: Icon specification dict.
            description: Optional description text.

        Returns:
            Updated template summary.
        """
        payload = {"name": name, "icon_info": icon_info, "description": description}
        return self._client.patch(
            f"/rag/pipeline/customized/templates/{template_id}",
            json=payload,
        )

    def delete_template(self, template_id: str) -> dict[str, Any]:
        """Delete a customized template.

        Args:
            template_id: Customized template ID.
        """
        return self._client.delete(f"/rag/pipeline/customized/templates/{template_id}")

    def export_template_dsl(self, template_id: str) -> str:
        """Export a customized template as DSL YAML content.

        Args:
            template_id: Customized template ID.

        Returns:
            YAML string of the template DSL.
        """
        data = self._client.post(f"/rag/pipeline/customized/templates/{template_id}")
        return data.get("data", "")

    # ------------------------------------------------------------------
    # DSL import
    # ------------------------------------------------------------------

    def import_pipeline_dsl(
        self,
        yaml_content: str | None = None,
        yaml_url: str | None = None,
        mode: str = "yaml-content",
        pipeline_id: str | None = None,
    ) -> dict[str, Any]:
        """Import a pipeline from DSL content or URL.

        Args:
            yaml_content: Raw YAML string (if importing inline).
            yaml_url: URL to a YAML file (if importing remotely).
            mode: Import mode (``"yaml-content"`` or ``"yaml-url"``).
            pipeline_id: Optional existing pipeline to overwrite.

        Returns:
            Import status dict with ``id``, ``status``, ``pipeline_id``.
        """
        payload: dict[str, Any] = {"mode": mode}
        if yaml_content:
            payload["yaml_content"] = yaml_content
        if yaml_url:
            payload["yaml_url"] = yaml_url
        if pipeline_id:
            payload["pipeline_id"] = pipeline_id

        return self._client.post("/rag/pipelines/imports", json=payload)

    def confirm_import(self, import_id: str) -> dict[str, Any]:
        """Confirm a pending DSL import.

        Args:
            import_id: Import job identifier from ``import_pipeline_dsl``.

        Returns:
            Final import status dict.
        """
        return self._client.post(f"/rag/pipelines/imports/{import_id}/confirm")
