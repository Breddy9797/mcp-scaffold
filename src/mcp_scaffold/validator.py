"""Schema validation and project scaffolding for MCP & OpenAI tool definitions."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List

_SAFE_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{1,63}$")


@dataclass(frozen=True)
class ValidationIssue:
    """Represents a schema validation error or warning."""

    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def _check_object_strict(node: Dict[str, Any], path: str, issues: List[ValidationIssue]) -> None:
    """Recursively verify OpenAI strict-mode rules on object JSON schemas."""
    if node.get("type") == "object":
        if node.get("additionalProperties") is not False:
            issues.append(
                ValidationIssue(
                    path=path,
                    message="Strict mode requires 'additionalProperties: false' on object schemas.",
                )
            )
        props = node.get("properties")
        if isinstance(props, dict):
            required = node.get("required")
            if not isinstance(required, list) or set(required) != set(props.keys()):
                issues.append(
                    ValidationIssue(
                        path=path,
                        message="Strict mode requires 'required' to list all keys in 'properties'.",
                    )
                )
            for key, sub in props.items():
                if isinstance(sub, dict):
                    _check_object_strict(sub, f"{path}.properties.{key}", issues)


def validate_tool_schema(schema: Dict[str, Any], strict: bool = True) -> List[ValidationIssue]:
    """Validate an MCP tool definition or OpenAI function-calling schema."""
    issues: List[ValidationIssue] = []

    if not isinstance(schema, dict):
        return [ValidationIssue(path="$", message="Tool definition must be a JSON object.")]

    # Support either {"name": ..., "inputSchema": ...} (MCP) or {"name": ..., "parameters": ...} (OpenAI)
    name = schema.get("name")
    if not isinstance(name, str) or not _SAFE_NAME_RE.match(name):
        issues.append(
            ValidationIssue(
                path="$.name",
                message="Tool 'name' must be 2-64 alphanumeric, dash, or underscore characters.",
            )
        )

    description = schema.get("description")
    if not isinstance(description, str) or len(description.strip()) < 5:
        issues.append(
            ValidationIssue(
                path="$.description",
                message="Tool 'description' should be a clear string of at least 5 characters.",
            )
        )

    params = schema.get("inputSchema") or schema.get("parameters")
    param_key = "inputSchema" if "inputSchema" in schema else "parameters"
    if not isinstance(params, dict):
        issues.append(
            ValidationIssue(
                path=f"$.{param_key}",
                message="Tool must define an 'inputSchema' (MCP) or 'parameters' (OpenAI) object.",
            )
        )
        return issues

    if params.get("type") != "object":
        issues.append(
            ValidationIssue(
                path=f"$.{param_key}.type",
                message="Root parameter schema 'type' must be 'object'.",
            )
        )

    if strict:
        _check_object_strict(params, f"$.{param_key}", issues)

    return issues


def scaffold_project(target_dir: Path, project_name: str) -> List[Path]:
    """Generate a clean starter MCP/OpenAI tool server skeleton in target_dir."""
    if not _SAFE_NAME_RE.match(project_name):
        raise ValueError(
            "Project name must be 2-64 alphanumeric, dash, or underscore characters."
        )

    target_dir.mkdir(parents=True, exist_ok=True)
    created: List[Path] = []

    tool_schema = {
        "name": f"{project_name.replace('-', '_')}_echo",
        "description": "Echo a sanitized message with character count metadata.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Text to echo."}
            },
            "required": ["message"],
            "additionalProperties": False,
        },
    }

    files = {
        "tool_schema.json": json.dumps(tool_schema, indent=2) + "\n",
        ".env.example": "# Add runtime environment variables here (never commit .env)\nAPI_KEY=your-key-here\n",
        ".gitignore": "__pycache__/\n*.py[cod]\n.env\n.venv/\n",
        "server.py": (
            '"""Minimal stdio JSON-RPC tool server."""\n\n'
            "import json\n"
            "import sys\n\n\n"
            "def handle_echo(message: str) -> dict:\n"
            '    return {"echo": message, "length": len(message)}\n\n\n'
            "def main() -> None:\n"
            "    for raw in sys.stdin:\n"
            "        raw = raw.strip()\n"
            "        if not raw:\n"
            "            continue\n"
            "        req = json.loads(raw)\n"
            '        msg = str(req.get("message", ""))\n'
            "        print(json.dumps(handle_echo(msg)), flush=True)\n\n\n"
            'if __name__ == "__main__":\n'
            "    main()\n"
        ),
        "README.md": (
            f"# {project_name}\n\n"
            "Generated by `mcp-scaffold`.\n\n"
            "## Quick Test\n\n"
            "```bash\n"
            'echo \'{"message": "hello"}\' | python server.py\n'
            "```\n"
        ),
    }

    for rel_path, content in files.items():
        out = target_dir / rel_path
        out.write_text(content, encoding="utf-8")
        created.append(out)

    return created
