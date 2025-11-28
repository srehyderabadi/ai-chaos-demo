#!/bin/bash
# Run the MCP Superassistant Proxy
# This exposes your local MCP servers to the Chrome Extension via SSE.

echo "Starting MCP Proxy..."
echo "Please copy the SSE URL provided below and paste it into the MCP Superassistant Chrome Extension."

npx -y @srbhptl39/mcp-superassistant-proxy --config mcp-proxy-config.json
