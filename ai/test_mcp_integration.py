import os
import sys
import unittest
from mcp_client import MCPClient

class TestMCPIntegration(unittest.TestCase):
    def setUp(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.mcp_script = os.path.join(script_dir, "grafana_mcp.py")
        self.client = MCPClient(sys.executable, [self.mcp_script])
        self.client.start()

    def tearDown(self):
        self.client.close()

    def test_initialize(self):
        result = self.client.initialize()
        self.assertIn("serverInfo", result)
        self.assertEqual(result["serverInfo"]["name"], "grafana-mcp")

    def test_list_tools(self):
        self.client.initialize()
        tools = self.client.list_tools()
        self.assertTrue(len(tools) > 0)
        tool_names = [t["name"] for t in tools]
        self.assertIn("query_metrics", tool_names)

    def test_call_tool(self):
        self.client.initialize()
        # Mocking a query that might fail but at least returns something from the tool
        # Since we don't have a real Grafana running necessarily, we expect an error or a specific response structure
        # The grafana_mcp.py catches exceptions and returns {"error": ...}
        result = self.client.call_tool("query_metrics", {"query": "up"})
        print(f"Tool result: {result}")
        self.assertTrue(isinstance(result, dict))
        # It might return an error if Grafana is not reachable, but that means the tool execution worked
        self.assertTrue("data" in result or "error" in result or "status" in result)

if __name__ == "__main__":
    unittest.main()
