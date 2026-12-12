# CLAUDE.md

India Toolkit MCP: stateless, no-auth, read-only tools (see README.md and SPEC.md).

- Commands: `uv run pytest`, `uv run ruff check .`, `uv run ruff format .`
- `uv` lives in the Python 3.12 Scripts dir; add it to PATH if `uv` is not found.
- Pinned `mcp<2` (2.x renamed FastMCP to MCPServer).
- Money is `Decimal` (see money.py), never float math. Inputs arrive as floats; convert with `dec()`.
- Domain modules are pure functions; server.py only validates and shapes output.
- Tax/GST rules are data in tax.py; any change needs a test with a hand-computed value.
- Never add tools that store or send user data anywhere; this server's safety comes from being stateless.
- Do not log inputs (they may contain incomes or IDs).
- Any GCP resource goes in `asia-south1`. Ask before deploying or adding dependencies.
