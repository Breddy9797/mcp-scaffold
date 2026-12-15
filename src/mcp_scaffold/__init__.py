"""mcp-scaffold: Generator and validator for MCP servers and OpenAI tool schemas."""

from .validator import ValidationIssue, scaffold_project, validate_tool_schema

__all__ = ["ValidationIssue", "scaffold_project", "validate_tool_schema"]
__version__ = "0.1.0"
