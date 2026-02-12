#!/usr/bin/env python3
"""List available RAG pipeline templates on a Dify instance.

Usage:
    python scripts/list_templates.py --base-url http://localhost/v1 --api-key sk-...
    python scripts/list_templates.py --type customized
    python scripts/list_templates.py --help
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.dify_client import DifyClient
from src.templates.template_service import TemplateService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
console = Console()


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--base-url", default=os.getenv("DIFY_BASE_URL", "http://localhost/v1"))
    parser.add_argument("--api-key", default=os.getenv("DIFY_API_KEY", ""))
    parser.add_argument("--type", choices=["built-in", "customized"], default="built-in", dest="template_type")
    parser.add_argument("--language", default=None, help="Language filter (e.g. en-US)")
    args = parser.parse_args()

    if not args.api_key:
        console.print("[red]Error:[/red] Provide --api-key or set DIFY_API_KEY.")
        sys.exit(1)

    client = DifyClient(base_url=args.base_url, api_key=args.api_key)
    svc = TemplateService(client)

    templates = svc.list_templates(args.template_type, args.language)

    table = Table(title=f"{args.template_type.title()} Pipeline Templates")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Chunk Mode")
    table.add_column("Description", max_width=60)
    for t in templates:
        table.add_row(
            t.get("id", ""),
            t.get("name", ""),
            t.get("chunk_structure", ""),
            (t.get("description", "") or "")[:60],
        )
    console.print(table)
    console.print(f"\n[dim]Total: {len(templates)} template(s)[/dim]")


if __name__ == "__main__":
    main()
