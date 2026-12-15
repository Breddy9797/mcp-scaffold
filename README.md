# mcp-scaffold

Zero-dependency CLI generator and strict-mode schema validator for Model Context Protocol (MCP) tool servers and OpenAI function-calling schemas.

## Features

- **Project Scaffolding (`mcp-scaffold init`)**: Generates a clean stdio JSON-RPC tool server, `.env.example`, `.gitignore`, and a strict-mode `tool_schema.json`.
- **Strict-Mode Validator (`mcp-scaffold validate`)**: Verifies `additionalProperties: false`, complete `required` property lists, and valid tool naming for OpenAI & MCP tool definitions.
- **Zero External Dependencies**: Runs on Python 3.10+ standard library.

## Installation

```bash
pip install -e .
```

## Quick Start

```bash
# Scaffold a new tool project
mcp-scaffold init weather-tool

# Validate a tool schema in strict mode
mcp-scaffold validate weather-tool/tool_schema.json
```

## Development

```bash
python -m unittest discover -s tests -v
```

## License

MIT
