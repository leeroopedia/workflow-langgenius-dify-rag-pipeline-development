#!/usr/bin/env python3
"""Export a RAG pipeline as DSL (YAML) for sharing or version control.

Usage:
    python scripts/export_pipeline.py --pipeline-id <ID> --output pipeline.yaml
    python scripts/export_pipeline.py --pipeline-id <ID> --include-secrets
    python scripts/export_pipeline.py --help
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.dify_client import DifyClient
from src.pipeline.publish_service import PublishService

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
    parser.add_argument("--pipeline-id", required=True, help="Pipeline ID to export")
    parser.add_argument("--output", "-o", default=None, help="Output file path (default: stdout)")
    parser.add_argument("--include-secrets", action="store_true", help="Include credential values")
    args = parser.parse_args()

    if not args.api_key:
        console.print("[red]Error:[/red] Provide --api-key or set DIFY_API_KEY.")
        sys.exit(1)

    client = DifyClient(base_url=args.base_url, api_key=args.api_key)
    pub_svc = PublishService(client)

    dsl = pub_svc.export_dsl(args.pipeline_id, include_secrets=args.include_secrets)

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(dsl)
        console.print(f"[green]Exported to {out}[/green] ({len(dsl)} chars)")
    else:
        print(dsl)


if __name__ == "__main__":
    main()
