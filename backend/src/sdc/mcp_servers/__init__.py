"""Read-only lookup tools (increments 2.2 and 2.7).

They start as plain local functions (2.2). In 2.7 each package gets a ``server.py`` that exposes
the same function as a read-only MCP server, and the agent must reach them through MCP only.
"""
