import sys
import os
import json

# Add the ai directory to sys.path
sys.path.append(os.path.join(os.getcwd(), "ai"))

try:
    from mcp_client import MCPClient
except ImportError:
    # Fallback if running from ai directory or other structure
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from ai.mcp_client import MCPClient

def test_connection():
    print("Testing Grafana connection via MCP...")
    
    # Path to the MCP server script
    # Assuming we are in the project root
    script_dir = os.path.join(os.getcwd(), "ai")
    mcp_script = os.path.join(script_dir, "grafana_mcp.py")
    
    if not os.path.exists(mcp_script):
        print(f"❌ Error: MCP script not found at {mcp_script}")
        sys.exit(1)
    
    client = MCPClient(sys.executable, [mcp_script])
    
    try:
        client.start()
        client.initialize()
        
        # Simple query to check if Prometheus is up
        query = "up"
        result = client.call_tool("query_metrics", {"query": query})
        
        if "error" in result:
            print("❌ Connection failed!")
            print(f"Error: {result['error']}")
            sys.exit(1)
        else:
            print("✅ Connection successful!")
            # The result from grafana_mcp is the direct JSON response from Grafana
            # It might be a dict or a string depending on how it's returned
            print(f"Data received: {str(result)[:100]}...")
            
    except Exception as e:
        print(f"❌ Connection failed with exception: {e}")
        sys.exit(1)
    finally:
        client.close()

if __name__ == "__main__":
    test_connection()
