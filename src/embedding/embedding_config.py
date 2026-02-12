"""Embedding and indexing node configuration helpers.

Corresponds to **Step 4** (Configure Embedding and Indexing) of the RAG
Pipeline Development workflow.

Embedding and vector-DB target configuration is set within the pipeline
graph's node data rather than through dedicated API endpoints.  This module
provides builder utilities for constructing the configuration dicts that get
stored in the pipeline graph when you call ``syncWorkflowDraft``.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from src.processing.processing_service import ChunkingMode

logger = logging.getLogger(__name__)


@dataclass
class EmbeddingConfig:
    """Configuration for the embedding stage of a RAG pipeline.

    Attributes:
        provider: Embedding model provider (e.g. ``"openai"``).
        model: Model identifier (e.g. ``"text-embedding-3-small"``).
        chunk_structure: Chunking mode that determines how text is split
            before embedding.
    """

    provider: str = "openai"
    model: str = "text-embedding-3-small"
    chunk_structure: ChunkingMode = ChunkingMode.TEXT_MODEL

    def to_node_data(self) -> dict[str, Any]:
        """Serialize to a dict suitable for pipeline graph node data.

        Returns:
            Dict with ``embedding_model_provider``, ``embedding_model``,
            and ``chunk_structure`` keys.
        """
        return {
            "embedding_model_provider": self.provider,
            "embedding_model": self.model,
            "chunk_structure": self.chunk_structure.value,
        }


@dataclass
class IndexingConfig:
    """Configuration for the indexing/vector-DB target.

    Attributes:
        search_method: Retrieval strategy (``"semantic"``, ``"full_text"``,
            ``"hybrid"``, ``"keyword"``).
        top_k: Number of chunks to retrieve.
        score_threshold: Minimum relevance score for returned chunks.
        extra: Additional provider-specific settings.
    """

    search_method: str = "semantic"
    top_k: int = 5
    score_threshold: float = 0.5
    extra: dict[str, Any] = field(default_factory=dict)

    def to_retrieval_model(self) -> dict[str, Any]:
        """Serialize to a Dify ``RetrievalConfig`` dict.

        Returns:
            Dict ready for use as the ``retrieval_model`` field.
        """
        config: dict[str, Any] = {
            "search_method": self.search_method,
            "top_k": self.top_k,
            "score_threshold": self.score_threshold,
        }
        config.update(self.extra)
        return config


def build_embedding_indexing_config(
    embedding: EmbeddingConfig | None = None,
    indexing: IndexingConfig | None = None,
) -> dict[str, Any]:
    """Combine embedding and indexing configs into a single dict.

    Args:
        embedding: Embedding configuration (uses defaults if ``None``).
        indexing: Indexing configuration (uses defaults if ``None``).

    Returns:
        Merged configuration dict.
    """
    emb = (embedding or EmbeddingConfig()).to_node_data()
    idx = (indexing or IndexingConfig()).to_retrieval_model()
    combined = {**emb, "retrieval_model": idx}
    logger.debug("Built embedding+indexing config: %s", combined)
    return combined
