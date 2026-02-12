"""Tests for the embedding configuration module."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.embedding.embedding_config import (
    EmbeddingConfig,
    IndexingConfig,
    build_embedding_indexing_config,
)
from src.processing.processing_service import ChunkingMode


def test_embedding_config_defaults() -> None:
    cfg = EmbeddingConfig()
    data = cfg.to_node_data()
    assert data["embedding_model_provider"] == "openai"
    assert data["embedding_model"] == "text-embedding-3-small"
    assert data["chunk_structure"] == "text_model"


def test_embedding_config_custom() -> None:
    cfg = EmbeddingConfig(
        provider="cohere",
        model="embed-v3",
        chunk_structure=ChunkingMode.QA_MODEL,
    )
    data = cfg.to_node_data()
    assert data["embedding_model_provider"] == "cohere"
    assert data["embedding_model"] == "embed-v3"
    assert data["chunk_structure"] == "qa_model"


def test_indexing_config_defaults() -> None:
    cfg = IndexingConfig()
    data = cfg.to_retrieval_model()
    assert data["search_method"] == "semantic"
    assert data["top_k"] == 5
    assert data["score_threshold"] == 0.5


def test_indexing_config_with_extra() -> None:
    cfg = IndexingConfig(
        search_method="hybrid",
        top_k=10,
        score_threshold=0.7,
        extra={"reranking_model": "bge-reranker"},
    )
    data = cfg.to_retrieval_model()
    assert data["search_method"] == "hybrid"
    assert data["top_k"] == 10
    assert data["reranking_model"] == "bge-reranker"


def test_build_combined_config() -> None:
    combined = build_embedding_indexing_config()
    assert "embedding_model_provider" in combined
    assert "embedding_model" in combined
    assert "chunk_structure" in combined
    assert "retrieval_model" in combined
    assert isinstance(combined["retrieval_model"], dict)


def test_build_combined_config_custom() -> None:
    emb = EmbeddingConfig(provider="voyageai", model="voyage-3")
    idx = IndexingConfig(search_method="full_text", top_k=3)
    combined = build_embedding_indexing_config(emb, idx)
    assert combined["embedding_model_provider"] == "voyageai"
    assert combined["retrieval_model"]["search_method"] == "full_text"
    assert combined["retrieval_model"]["top_k"] == 3
