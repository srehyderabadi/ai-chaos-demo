# Run the MCP Superassistant Proxy
# This exposes your local MCP servers to the Chrome Extension via SSE.

Write-Host "Starting MCP Proxy..."
Write-Host "Please copy the SSE URL provided below and paste it into the MCP Superassistant Chrome Extension."

npx -y @srbhptl39/mcp-superassistant-proxy --config mcp-proxy-config.json
