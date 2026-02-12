# Dify RAG Pipeline Development

> Build, customize, and execute RAG (Retrieval-Augmented Generation) data processing pipelines for knowledge base indexing on the Dify platform.

## Overview

### What is this?

A Python SDK and CLI toolkit for developing RAG pipelines in [Dify](https://github.com/langgenius/dify). RAG pipelines define how documents flow from datasource plugins through processing nodes (chunking, transformation, embedding) into vector databases. This project wraps Dify's RAG pipeline APIs into a clean, scriptable interface.

### Why use this?

When the default knowledge base chunking configuration isn't enough, you need fine-grained control over how documents are processed before indexing. Without this workflow you'd have to manually click through the Dify UI for every pipeline customization, with no way to version-control, share, or automate your indexing configurations. This SDK lets you:

- Script and automate pipeline creation from templates
- Version-control pipeline configurations as YAML DSL files
- Test pipeline execution programmatically before production use
- Publish customized pipelines as reusable templates

### When to use this?

Use this workflow when you need to go beyond Dify's default document processing:

**Example use cases:**
- Custom document preprocessing for specialized formats (legal contracts, scientific papers)
- Multi-source data aggregation pipelines combining local files, web crawls, and online drives
- Automated pipeline deployment as part of a CI/CD process
- Batch-testing different chunking strategies across multiple embedding models

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running [Dify](https://github.com/langgenius/dify) instance (v1.13+)
- A Dify API key (generated from the Dify dashboard)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-langgenius-dify-rag-pipeline-development.git
cd workflow-langgenius-dify-rag-pipeline-development
pip install -r requirements.txt
```

### Basic Usage

```bash
# List available pipeline templates
python scripts/list_templates.py --base-url http://localhost/v1 --api-key sk-your-key

# Run the full pipeline workflow
python scripts/run_pipeline.py --config config/default.yaml --api-key sk-your-key

# Export a pipeline as YAML
python scripts/export_pipeline.py --pipeline-id <ID> --output my_pipeline.yaml --api-key sk-your-key
```

You can also set environment variables instead of passing flags:

```bash
export DIFY_BASE_URL="http://localhost/v1"
export DIFY_API_KEY="sk-your-key"
python scripts/run_pipeline.py
```

---

## Project Structure

```
workflow-langgenius-dify-rag-pipeline-development/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default pipeline configuration
├── src/
│   ├── __init__.py
│   ├── client/
│   │   ├── __init__.py
│   │   └── dify_client.py        # HTTP client for Dify API
│   ├── templates/
│   │   ├── __init__.py
│   │   └── template_service.py   # Template discovery and management
│   ├── datasource/
│   │   ├── __init__.py
│   │   └── datasource_service.py # Datasource plugin configuration
│   ├── processing/
│   │   ├── __init__.py
│   │   └── processing_service.py # Processing node parameters
│   ├── embedding/
│   │   ├── __init__.py
│   │   └── embedding_config.py   # Embedding and indexing config
│   └── pipeline/
│       ├── __init__.py
│       ├── execution_service.py  # Pipeline test runs
│       └── publish_service.py    # Publishing and DSL export
├── scripts/
│   ├── run_pipeline.py           # Full workflow entry point
│   ├── list_templates.py         # Template listing utility
│   └── export_pipeline.py        # DSL export utility
└── tests/
    ├── __init__.py
    ├── test_client.py
    └── test_embedding_config.py
```

**Why this structure?** The codebase mirrors the six steps of the RAG pipeline workflow. Each `src/` subdirectory maps to a pipeline concern (templates, datasources, processing, embedding, execution, publishing), making it straightforward to find and modify the code responsible for each stage. The `scripts/` directory provides ready-to-use entry points, while `config/` keeps deployment-specific settings separate from logic.

---

## Configuration

All settings live in `config/default.yaml`. Copy it to create environment-specific configs:

```bash
cp config/default.yaml config/production.yaml
python scripts/run_pipeline.py --config config/production.yaml
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dify.base_url` | Dify instance API URL | `http://localhost/v1` |
| `dify.api_key` | API key for authentication | (empty, use env var) |
| `pipeline.template_type` | Template source: `built-in` or `customized` | `built-in` |
| `pipeline.template_id` | Specific template to select | (empty = list all) |
| `datasource.type` | Datasource type | `local_file` |
| `processing.chunk_mode` | Chunking strategy | `text_model` |
| `processing.max_tokens` | Max tokens per chunk | `500` |
| `processing.chunk_overlap` | Overlap between chunks | `50` |
| `embedding.provider` | Embedding model provider | `openai` |
| `embedding.model` | Embedding model ID | `text-embedding-3-small` |
| `execution.preview_first` | Run preview before full execution | `true` |
| `export.include_secrets` | Include credentials in DSL export | `false` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows six steps, each handled by a dedicated service module:

#### Step 1: Select Pipeline Template

Browse built-in or customized templates to find a starting point:

```python
from src.client import DifyClient
from src.templates import TemplateService

client = DifyClient(base_url="http://localhost/v1", api_key="sk-...")
svc = TemplateService(client)

# List available templates
templates = svc.list_templates(template_type="built-in", language="en-US")

# Get full template details including node graph
detail = svc.get_template(template_id="tmpl-abc123", template_type="built-in")
```

#### Step 2: Configure Datasource Nodes

Set up where documents come from:

```python
from src.datasource import DatasourceService

ds_svc = DatasourceService(client)
plugins = ds_svc.list_datasource_plugins()

# Configure credentials for a provider
ds_svc.update_credentials(
    provider="notion",
    plugin_id="plugin-xyz",
    credentials={"api_token": "secret-..."},
    name="My Notion Connection",
)
```

#### Step 3: Configure Processing Nodes

Query configurable parameters for processing nodes:

```python
from src.processing import ProcessingService

proc_svc = ProcessingService(client)
variables = proc_svc.get_draft_processing_params(
    pipeline_id="pipe-123",
    node_id="node-456",
)
```

#### Step 4: Configure Embedding and Indexing

Build embedding and retrieval configuration:

```python
from src.embedding.embedding_config import (
    EmbeddingConfig, IndexingConfig, build_embedding_indexing_config
)
from src.processing.processing_service import ChunkingMode

config = build_embedding_indexing_config(
    embedding=EmbeddingConfig(provider="openai", model="text-embedding-3-large"),
    indexing=IndexingConfig(search_method="hybrid", top_k=10),
)
```

#### Step 5: Test Pipeline Execution

Run a preview to validate without indexing:

```python
from src.pipeline import ExecutionService

exec_svc = ExecutionService(client)
result = exec_svc.run_pipeline(
    pipeline_id="pipe-123",
    inputs={},
    start_node_id="start-node",
    datasource_type="local_file",
    datasource_info_list=[{"file_ids": ["file-abc"]}],
    is_preview=True,
)
```

#### Step 6: Publish and Export

Save as a reusable template or export as YAML:

```python
from src.pipeline import PublishService

pub_svc = PublishService(client)

# Publish as customized template
pub_svc.publish_as_customized(
    pipeline_id="pipe-123",
    name="My Custom Pipeline",
    icon_info={"icon_type": "emoji", "icon": "🔧"},
)

# Export as DSL YAML
dsl = pub_svc.export_dsl(pipeline_id="pipe-123")
```

### Advanced Options

All scripts support `--help` for full argument documentation:

```bash
python scripts/run_pipeline.py --help
python scripts/list_templates.py --help
python scripts/export_pipeline.py --help
```

Environment variables:
- `DIFY_BASE_URL` - Dify instance URL (overridden by `--base-url`)
- `DIFY_API_KEY` - API key (overridden by `--api-key`)

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses type hints throughout. Check types with:

```bash
pip install mypy
mypy src/
```

---

## References

- [Dify GitHub Repository](https://github.com/langgenius/dify) - Source platform
- [Dify Documentation](https://docs.dify.ai) - Official docs
- [Dify RAG Pipeline API](https://docs.dify.ai) - API reference for pipeline endpoints

---

## License

MIT License. See the [Dify repository](https://github.com/langgenius/dify) for the platform's own licensing terms.
