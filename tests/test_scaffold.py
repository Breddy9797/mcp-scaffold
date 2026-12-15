"""Unit tests for mcp-scaffold."""

import json
import tempfile
import unittest
from pathlib import Path

from mcp_scaffold.cli import main
from mcp_scaffold.validator import scaffold_project, validate_tool_schema


class TestMCPScaffold(unittest.TestCase):
    def test_validate_strict_schema_pass_and_fail(self) -> None:
        valid = {
            "name": "search_docs",
            "description": "Search project documentation by keyword.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
                "additionalProperties": False,
            },
        }
        self.assertEqual(validate_tool_schema(valid, strict=True), [])

        invalid = {
            "name": "bad tool",
            "description": "hi",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
            },
        }
        issues = validate_tool_schema(invalid, strict=True)
        self.assertGreaterEqual(len(issues), 3)

    def test_scaffold_and_cli_validate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_dir = Path(tmp) / "demo-tool"
            created = scaffold_project(project_dir, "demo-tool")
            self.assertGreaterEqual(len(created), 5)
            schema_file = project_dir / "tool_schema.json"
            self.assertTrue(schema_file.exists())
            self.assertEqual(main(["validate", str(schema_file)]), 0)
            parsed = json.loads(schema_file.read_text(encoding="utf-8"))
            self.assertEqual(parsed["inputSchema"]["additionalProperties"], False)


if __name__ == "__main__":
    unittest.main()
