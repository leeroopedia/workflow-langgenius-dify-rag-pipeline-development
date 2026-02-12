#!/usr/bin/env python3
"""Run the full RAG pipeline workflow end-to-end.

This is the primary entry point.  It walks through the six workflow steps:

1. Select a pipeline template
2. Configure datasource nodes
3. Configure processing nodes
4. Configure embedding and indexing
5. Test pipeline execution (preview)
6. Publish and/or export

Usage:
    python scripts/run_pipeline.py --config config/default.yaml
    python scripts/run_pipeline.py --base-url http://localhost/v1 --api-key sk-...
    python scripts/run_pipeline.py --help
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.dify_client import DifyClient
from src.datasource.datasource_service import DatasourceService
from src.embedding.embedding_config import (
    EmbeddingConfig,
    IndexingConfig,
    build_embedding_indexing_config,
)
from src.pipeline.execution_service import ExecutionService
from src.pipeline.publish_service import PublishService
from src.processing.processing_service import ChunkingMode, ProcessingService
from src.templates.template_service import TemplateService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
console = Console()


def load_config(path: str) -> dict[str, Any]:
    """Load YAML configuration from *path*."""
    with open(path) as fh:
        return yaml.safe_load(fh)


# -----------------------------------------------------------------------
# Step implementations
# -----------------------------------------------------------------------


def step1_select_template(
    template_svc: TemplateService,
    cfg: dict[str, Any],
) -> dict[str, Any] | None:
    """Step 1 - List available templates and optionally fetch one."""
    pipeline_cfg = cfg.get("pipeline", {})
    template_type = pipeline_cfg.get("template_type", "built-in")
    language = pipeline_cfg.get("language")
    template_id = pipeline_cfg.get("template_id", "")

    console.rule("[bold]Step 1: Select Pipeline Template[/bold]")

    templates = template_svc.list_templates(template_type, language)
    if not templates:
        console.print("[yellow]No templates found.[/yellow]")
        return None

    table = Table(title=f"{template_type.title()} Templates")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Chunk Mode")
    table.add_column("Description", max_width=50)
    for t in templates:
        table.add_row(
            t.get("id", ""),
            t.get("name", ""),
            t.get("chunk_structure", ""),
            (t.get("description", "") or "")[:50],
        )
    console.print(table)

    if template_id:
        detail = template_svc.get_template(template_id, template_type)
        console.print(f"[green]Selected template:[/green] {detail.get('name')}")
        return detail

    console.print("[dim]Set pipeline.template_id in config to select a template.[/dim]")
    return None


def step2_configure_datasource(
    ds_svc: DatasourceService,
    cfg: dict[str, Any],
) -> None:
    """Step 2 - List datasource plugins and show credential info."""
    console.rule("[bold]Step 2: Configure Datasource Nodes[/bold]")

    plugins = ds_svc.list_datasource_plugins()

    table = Table(title="Available Datasource Plugins")
    table.add_column("Index", style="dim")
    table.add_column("Plugin", style="cyan")
    for i, p in enumerate(plugins):
        name = p.get("name", p.get("plugin_id", f"plugin-{i}"))
        table.add_row(str(i + 1), name)
    console.print(table)

    ds_cfg = cfg.get("datasource", {})
    provider = ds_cfg.get("provider")
    plugin_id = ds_cfg.get("plugin_id")
    if provider and plugin_id:
        creds = ds_svc.get_credentials(provider, plugin_id)
        console.print(
            f"[green]Credential schema for {provider}:[/green] "
            f"{len(creds)} field(s)"
        )
    else:
        console.print(
            "[dim]Set datasource.provider and datasource.plugin_id to "
            "configure credentials.[/dim]"
        )


def step3_configure_processing(
    proc_svc: ProcessingService,
    cfg: dict[str, Any],
    pipeline_id: str | None,
) -> None:
    """Step 3 - Show processing node parameters."""
    console.rule("[bold]Step 3: Configure Processing Nodes[/bold]")

    if not pipeline_id:
        console.print("[yellow]No pipeline selected; skipping.[/yellow]")
        return

    proc_cfg = cfg.get("processing", {})
    console.print(f"  Chunk mode : {proc_cfg.get('chunk_mode', 'text_model')}")
    console.print(f"  Max tokens : {proc_cfg.get('max_tokens', 500)}")
    console.print(f"  Overlap    : {proc_cfg.get('chunk_overlap', 50)}")
    console.print(f"  Separator  : {proc_cfg.get('separator', '\\n\\n')!r}")
    console.print(
        "[dim]Processing parameters are applied when the pipeline runs.[/dim]"
    )


def step4_configure_embedding(cfg: dict[str, Any]) -> dict[str, Any]:
    """Step 4 - Build embedding and indexing config."""
    console.rule("[bold]Step 4: Configure Embedding & Indexing[/bold]")

    emb_cfg = cfg.get("embedding", {})
    proc_cfg = cfg.get("processing", {})

    embedding = EmbeddingConfig(
        provider=emb_cfg.get("provider", "openai"),
        model=emb_cfg.get("model", "text-embedding-3-small"),
        chunk_structure=ChunkingMode(proc_cfg.get("chunk_mode", "text_model")),
    )
    indexing = IndexingConfig()
    combined = build_embedding_indexing_config(embedding, indexing)

    table = Table(title="Embedding & Indexing Configuration")
    table.add_column("Key", style="cyan")
    table.add_column("Value", style="green")
    for k, v in combined.items():
        table.add_row(k, str(v))
    console.print(table)

    return combined


def step5_test_execution(
    exec_svc: ExecutionService,
    cfg: dict[str, Any],
    pipeline_id: str | None,
) -> None:
    """Step 5 - Run the pipeline in preview mode."""
    console.rule("[bold]Step 5: Test Pipeline Execution[/bold]")

    if not pipeline_id:
        console.print("[yellow]No pipeline selected; skipping test run.[/yellow]")
        return

    ds_cfg = cfg.get("datasource", {})
    datasource_type = ds_cfg.get("type", "local_file")

    console.print(f"Running preview for pipeline [cyan]{pipeline_id}[/cyan] ...")
    try:
        result = exec_svc.run_pipeline(
            pipeline_id=pipeline_id,
            inputs={},
            start_node_id="",
            datasource_type=datasource_type,
            datasource_info_list=[],
            is_preview=True,
        )
        status = result.get("data", {}).get("status", "unknown")
        console.print(f"[green]Preview status:[/green] {status}")
    except Exception as exc:
        console.print(f"[red]Preview failed:[/red] {exc}")


def step6_publish(
    pub_svc: PublishService,
    cfg: dict[str, Any],
    pipeline_id: str | None,
) -> None:
    """Step 6 - Publish pipeline and/or export DSL."""
    console.rule("[bold]Step 6: Publish & Export[/bold]")

    if not pipeline_id:
        console.print("[yellow]No pipeline selected; skipping publish.[/yellow]")
        return

    export_cfg = cfg.get("export", {})
    include_secrets = export_cfg.get("include_secrets", False)

    try:
        dsl = pub_svc.export_dsl(pipeline_id, include_secrets=include_secrets)
        if dsl:
            out_path = Path("output") / f"pipeline_{pipeline_id}.yaml"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(dsl)
            console.print(f"[green]DSL exported to[/green] {out_path}")
    except Exception as exc:
        console.print(f"[red]Export failed:[/red] {exc}")


# -----------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        default="config/default.yaml",
        help="Path to YAML configuration file (default: config/default.yaml)",
    )
    parser.add_argument("--base-url", help="Dify API base URL")
    parser.add_argument("--api-key", help="Dify API key")
    args = parser.parse_args()

    cfg = load_config(args.config)
    dify_cfg = cfg.get("dify", {})

    base_url = args.base_url or dify_cfg.get("base_url") or os.getenv("DIFY_BASE_URL", "http://localhost/v1")
    api_key = args.api_key or dify_cfg.get("api_key") or os.getenv("DIFY_API_KEY", "")

    if not api_key:
        console.print(
            "[red]Error:[/red] No API key provided. Set --api-key, "
            "config dify.api_key, or DIFY_API_KEY env var."
        )
        sys.exit(1)

    client = DifyClient(base_url=base_url, api_key=api_key)
    template_svc = TemplateService(client)
    ds_svc = DatasourceService(client)
    proc_svc = ProcessingService(client)
    exec_svc = ExecutionService(client)
    pub_svc = PublishService(client)

    console.print(f"\n[bold]Dify RAG Pipeline Development[/bold]")
    console.print(f"Connected to: {base_url}\n")

    # Step 1
    template = step1_select_template(template_svc, cfg)
    pipeline_id = template.get("id") if template else None

    # Step 2
    step2_configure_datasource(ds_svc, cfg)

    # Step 3
    step3_configure_processing(proc_svc, cfg, pipeline_id)

    # Step 4
    step4_configure_embedding(cfg)

    # Step 5
    exec_cfg = cfg.get("execution", {})
    if exec_cfg.get("preview_first", True):
        step5_test_execution(exec_svc, cfg, pipeline_id)

    # Step 6
    step6_publish(pub_svc, cfg, pipeline_id)

    console.print("\n[bold green]Pipeline workflow complete.[/bold green]")


if __name__ == "__main__":
    main()
