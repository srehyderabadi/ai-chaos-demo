import requests
import json
import subprocess
import sys

# Configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.1"

def run_mcp_tool(tool_name, arguments):
    """
    Simulates the MCP host calling the MCP server script.
    
    In a real scenario, an MCP client would handle this connection.
    Here we just spawn the python script as a subprocess and send JSON-RPC.
    
    Args:
        tool_name (str): The name of the tool to execute.
        arguments (dict): The arguments for the tool.
        
    Returns:
        str: The text content of the tool result or an error message.
    """
    cmd = [sys.executable, "ai/grafana_mcp.py"]
    process = subprocess.Popen(
        cmd, 
        stdin=subprocess.PIPE, 
        stdout=subprocess.PIPE, 
        stderr=sys.stderr,
        text=True
    )
    
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    
    stdout, _ = process.communicate(input=json.dumps(request) + "\n")
    response = json.loads(stdout)
    
    if "result" in response and "content" in response["result"]:
        return response["result"]["content"][0]["text"]
    return "Error executing tool"

def chat_with_ollama(prompt):
    """
    Interacts with the Ollama API to process the user prompt.
    It handles tool calls by executing the local MCP script.
    
    Args:
        prompt (str): The user's input prompt.
    """
    messages = [
        {
            "role": "system", 
            "content": """You are an expert SRE (Site Reliability Engineer) assistant. 
Your goal is to detect anomalies in the system, specifically availability drops and error spikes.
You have access to a tool called 'query_metrics' to query Grafana. 

When asked to analyze the system:
1. **Time Range**: If the user specifies a time range (e.g., "last 10 minutes"), adjust your PromQL queries accordingly (e.g., use `[10m]` instead of `[1m]`).
2. **Queries**: 
   - For current status/rates: `sum by (status) (rate(http_requests_total[1m]))`
   - For counts over time (to calculate percentages): `sum by (status) (increase(http_requests_total[<time_range>]))`
3. **Analysis**:
   - **Healthy**: Mostly 200 status codes.
   - **Anomaly**: Any presence of 5xx or 4xx status codes.
   - **Percentages**: If asked, calculate the percentage of 200 vs non-200 requests based on the data.
4. If you see non-200 status codes, report them immediately as a **CRITICAL ANOMALY** and specify the error code."""
        },
        {"role": "user", "content": prompt}
    ]
    
    # tools definition for Ollama
    tools = [
        {
            "type": "function",
            "function": {
                "name": "query_metrics",
                "description": "Query metrics from Grafana/Prometheus using PromQL.",
                "parameters": {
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
        }
    ]
    
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": tools,
        "stream": False
    }
    
    print(f"User: {prompt}")
    
    response = requests.post(OLLAMA_URL, json=payload)
    response_json = response.json()
    print(f"DEBUG: Ollama Response: {json.dumps(response_json, indent=2)}")
    
    if "error" in response_json:
        print(f"Error from Ollama: {response_json['error']}")
        return

    message = response_json.get("message", {})
    if not message:
        print("Error: No message in response")
        return
    
    if message.get("tool_calls"):
        for tool_call in message["tool_calls"]:
            function = tool_call["function"]
            name = function["name"]
            args = function["arguments"]
            
            print(f"AI is calling tool: {name} with args: {args}")
            
            tool_result = run_mcp_tool(name, args)
            print(f"Tool Result: {tool_result[:200]}...") # Truncate for display
            
            # Add tool result to messages
            messages.append(message)
            messages.append({
                "role": "tool",
                "content": tool_result,
            })
            
            # Follow up with Ollama
            payload["messages"] = messages
            del payload["tools"] # Don't need to send tools again for the follow-up? Or maybe we do.
            
            final_response = requests.post(OLLAMA_URL, json=payload)
            final_json = final_response.json()
            print(f"AI: {final_json['message']['content']}")
    else:
        print(f"AI: {message['content']}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        prompt = sys.argv[1]
    else:
        prompt = "Check the request rate of the podinfo application."
    
    chat_with_ollama(prompt)
