"""Command-line interface for mcp-scaffold."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .validator import scaffold_project, validate_tool_schema


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="mcp-scaffold",
        description="Scaffold MCP/OpenAI tool servers and validate strict JSON tool schemas.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_cmd = subparsers.add_parser("init", help="Create a new MCP/OpenAI tool project.")
    init_cmd.add_argument("name", help="Project name (alphanumeric, dashes, underscores).")
    init_cmd.add_argument(
        "--dir",
        default=None,
        help="Target directory (default: ./<name>).",
    )

    val_cmd = subparsers.add_parser("validate", help="Validate a tool JSON schema file.")
    val_cmd.add_argument("schema_file", help="Path to JSON tool schema.")
    val_cmd.add_argument(
        "--non-strict",
        action="store_true",
        help="Disable OpenAI strict-mode checks (additionalProperties/required).",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        target = Path(args.dir) if args.dir else Path(args.name)
        created = scaffold_project(target, args.name)
        print(f"Scaffolded '{args.name}' ({len(created)} files) at {target}")
        return 0

    if args.command == "validate":
        path = Path(args.schema_file)
        if not path.exists():
            print(f"Error: schema file '{path}' not found.", file=sys.stderr)
            return 2
        data = json.loads(path.read_text(encoding="utf-8"))
        issues = validate_tool_schema(data, strict=not args.non_strict)
        if not issues:
            print(f"Schema '{path}' is valid.")
            return 0
        for issue in issues:
            print(f"[ERROR] {issue.path}: {issue.message}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
