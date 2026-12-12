"""Entrypoint. MCP_TRANSPORT=stdio (default) or http (streamable HTTP on $PORT, path /mcp)."""

import logging
import sys

from india_toolkit.server import HTTP, mcp


def main() -> None:
    logging.basicConfig(level=logging.WARNING, stream=sys.stderr)  # stdout is the protocol
    mcp.run("streamable-http" if HTTP else "stdio")


if __name__ == "__main__":
    main()
