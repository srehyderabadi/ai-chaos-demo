import sys
import json
import requests
import os

# Configuration
GRAFANA_URL = os.getenv("GRAFANA_URL", "http://localhost/grafana")
GRAFANA_USER = os.getenv("GRAFANA_USER", "admin")
GRAFANA_PASS = os.getenv("GRAFANA_PASS", "admin")

def query_prometheus(query):
    """
    Query Prometheus datasource in Grafana.
    
    Args:
        query (str): The PromQL query.
        
    Returns:
        dict: The JSON response from Grafana.
    """
    # First, get the datasource ID for Prometheus (assuming it's named 'Prometheus')
    # For simplicity in this demo, we'll assume we can query via the legacy API or proxy.
    # A more robust way is to use the /api/ds/query endpoint.
    
    url = f"{GRAFANA_URL}/api/datasources/proxy/1/api/v1/query" # Assuming DS ID 1 is Prometheus
    # If ID 1 fails, we might need to look it up. But for a fresh K3D install, it's usually 1.
    
    try:
        response = requests.get(
            url, 
            params={'query': query}, 
            auth=(GRAFANA_USER, GRAFANA_PASS)
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def list_tools():
    """
    Lists the available tools for this MCP server.
    
    Returns:
        list: A list of tool definitions.
    """
    return [
        {
            "name": "query_metrics",
            "description": "Query metrics from Grafana/Prometheus using PromQL.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The PromQL query to execute."
                    }
                },
                "required": ["query"]
            }
        }
    ]

def handle_call(tool_name, arguments):
    """
    Handles a tool execution request.
    
    Args:
        tool_name (str): The name of the tool.
        arguments (dict): The arguments for the tool.
        
    Returns:
        dict: The result of the tool execution.
    """
    if tool_name == "query_metrics":
        return query_prometheus(arguments["query"])
    return {"error": "Tool not found"}

def main():
    """
    Main loop for the MCP server.
    Reads JSON-RPC requests from stdin and writes responses to stdout.
    """
    # Simple stdio JSON-RPC loop for MCP
    for line in sys.stdin:
        try:
            line = line.strip()
            if not line:
                continue

            request = json.loads(line)
            method = request.get("method")
            
            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "grafana-mcp",
                            "version": "0.1.0"
                        }
                    }
                }
            elif method == "notifications/initialized":
                # Client acknowledging initialization
                continue
            elif method == "tools/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "tools": list_tools()
                    }
                }
            elif method == "tools/call":
                params = request.get("params", {})
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                result = handle_call(tool_name, arguments)
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result)
                            }
                        ]
                    }
                }
            elif method == "resources/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "resources": []
                    }
                }
            elif method == "prompts/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "prompts": []
                    }
                }
            elif method == "ping":
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {}
                }
            elif method == "notifications/cancelled":
                continue
            else:
                if request.get("id") is None:
                    continue
                    
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}"
                    }
                }
            
            response_str = json.dumps(response) + "\n"
            sys.stdout.write(response_str)
            sys.stdout.flush()
            
        except Exception as e:
            # Log errors to stderr but keep running
            sys.stderr.write(f"Error: {e}\n")
            sys.stderr.flush()

if __name__ == "__main__":
    try:

        main()
    except Exception as e:
        sys.stderr.write(f"CRITICAL ERROR: {e}\n")
        sys.stderr.flush()
        sys.exit(1)
