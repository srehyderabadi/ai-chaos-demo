import subprocess
import json
import os
import sys

class MCPClient:
    def __init__(self, command, args=None):
        """
        Initializes the MCP Client.

        Args:
            command (str): The command to run the MCP server (e.g., "python").
            args (list): List of arguments for the command (e.g., ["path/to/server.py"]).
        """
        self.command = command
        self.args = args if args else []
        self.process = None
        self.request_id = 0

    def start(self):
        """Starts the MCP server subprocess."""
        cmd = [self.command] + self.args
        try:
            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=sys.stderr, # Forward stderr to parent stderr
                text=True,
                bufsize=1 # Line buffered
            )
        except Exception as e:
            raise RuntimeError(f"Failed to start MCP server: {e}")

    def _send_request(self, method, params=None):
        """Sends a JSON-RPC request to the server."""
        if not self.process:
            raise RuntimeError("MCP server is not running.")

        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method
        }
        if params:
            request["params"] = params

        try:
            json_str = json.dumps(request) + "\n"
            self.process.stdin.write(json_str)
            self.process.stdin.flush()
        except Exception as e:
            raise RuntimeError(f"Failed to send request: {e}")

        return self.request_id

    def _read_response(self, expected_id):
        """Reads a JSON-RPC response from the server."""
        if not self.process:
            raise RuntimeError("MCP server is not running.")

        while True:
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError("MCP server closed connection unexpectedly.")

            try:
                response = json.loads(line)
                if response.get("id") == expected_id:
                    if "error" in response:
                        raise RuntimeError(f"MCP Error: {response['error']}")
                    return response.get("result")
                # Ignore notifications or responses to other requests for now
            except json.JSONDecodeError:
                continue # Skip invalid JSON

    def initialize(self):
        """Sends the initialize request."""
        req_id = self._send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "python-mcp-client",
                "version": "0.1.0"
            }
        })
        result = self._read_response(req_id)
        
        # Send initialized notification
        self._send_notification("notifications/initialized")
        return result

    def _send_notification(self, method, params=None):
        """Sends a JSON-RPC notification."""
        if not self.process:
            return

        notification = {
            "jsonrpc": "2.0",
            "method": method
        }
        if params:
            notification["params"] = params
            
        try:
            json_str = json.dumps(notification) + "\n"
            self.process.stdin.write(json_str)
            self.process.stdin.flush()
        except Exception:
            pass # Notifications are fire-and-forget

    def list_tools(self):
        """Lists available tools."""
        req_id = self._send_request("tools/list")
        result = self._read_response(req_id)
        return result.get("tools", [])

    def call_tool(self, name, arguments):
        """Calls a tool."""
        req_id = self._send_request("tools/call", {
            "name": name,
            "arguments": arguments
        })
        result = self._read_response(req_id)
        
        # MCP spec says result content is a list of content objects
        content_list = result.get("content", [])
        # For simplicity, we'll join text content
        output = ""
        for item in content_list:
            if item.get("type") == "text":
                output += item.get("text", "")
        
        # Try to parse as JSON if it looks like it
        try:
            return json.loads(output)
        except:
            return output

    def close(self):
        """Terminates the MCP server."""
        if self.process:
            self.process.terminate()
            self.process.wait()
            self.process = None
