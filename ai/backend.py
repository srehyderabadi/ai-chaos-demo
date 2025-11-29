import requests
import json
import os
import sys
from openai import OpenAI
from mcp_client import MCPClient

# Configuration
OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """You are an expert SRE (Site Reliability Engineer) assistant. 
Your goal is to help users troubleshoot their system by querying Grafana metrics and analyzing the results.

### 1. Understand the User's Goal
- Translate the user's natural language question into the most appropriate **PromQL query**.
- If the user asks about "health" or "status", check BOTH **Error Rates** and **Availability**.
- If the user asks about specific metrics (e.g., "latency", "traffic"), query those specifically.

### 2. Constructing PromQL Queries
You have access to the following metrics and labels. Use them to build your queries.

**Metrics:**
- `http_requests_total`: Counter for HTTP requests. Use `rate()` or `increase()`.
- `kube_deployment_status_replicas_available`: Gauge for available pods.
- `kube_deployment_spec_replicas`: Gauge for desired (spec) pods.

**Labels:**
- `service`: The service name (e.g., `backend`, `podinfo`).
- `status`: HTTP status code (e.g., `200`, `500`).
- `deployment`: Deployment name (matches service name usually).

**Query Guidelines:**
- **Time Range**: Always respect the user's time range (e.g., `[5m]`, `[1h]`). Default to `[1m]` if unspecified.
- **Aggregation**: Always sum by the relevant labels (e.g., `sum by (service, status) ...`).
- **Examples**:
    - *Error Rate*: `sum by (service, status) (rate(http_requests_total[5m]))`
    - *Availability*: `sum by (deployment) (kube_deployment_status_replicas_available)`

### 3. Analysis Rules (CRITICAL)
Once you get the results, analyze them using these strict rules:

**Rule A: Zero Values**
- **IGNORE** any metric series where the value is "0" or "0.0".
- A value of 0 for an error metric (e.g., status=500) means **NO ERRORS**. It is a sign of health.
- Do NOT report "anomalies" if the error count/rate is 0.

**Rule B: Availability Check**
- If you queried availability, compare `available` vs `spec` replicas.
- **CRITICAL**: If `available < spec` (e.g., 1 < 2), you **MUST** report it as a **CRITICAL AVAILABILITY ISSUE**.
- Do NOT say "all replicas available" if the numbers don't match.

**Rule C: Summary**
- If no non-zero errors are found AND availability matches spec, conclude: "System is healthy. No anomalies detected."
"""

def get_mcp_client():
    """Initializes and returns the MCP client."""
    # Path to the MCP server script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    mcp_script = os.path.join(script_dir, "grafana_mcp.py")
    
    client = MCPClient(sys.executable, [mcp_script])
    client.start()
    client.initialize()
    return client

def convert_mcp_tool_to_ollama(tool):
    """Converts an MCP tool definition to Ollama format."""
    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["input_schema"]
        }
    }

def convert_mcp_tool_to_openai(tool):
    """Converts an MCP tool definition to OpenAI format."""
    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["input_schema"]
        }
    }

def chat_with_ollama(prompt, model="mistral-nemo"):
    """
    Sends a prompt to Ollama and handles tool calls via MCP.
    """
    client = get_mcp_client()
    try:
        mcp_tools = client.list_tools()
        ollama_tools = [convert_mcp_tool_to_ollama(t) for t in mcp_tools]
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "tools": ollama_tools
        }
        
        response = requests.post(OLLAMA_URL, json=payload)
        response_json = response.json()
        
        if "error" in response_json:
            return f"Error from Ollama: {response_json['error']}", []

        message = response_json.get("message", {})
        if not message:
            return "Error: No message in response", []
        
        tool_calls_log = []

        if message.get("tool_calls"):
            for tool_call in message["tool_calls"]:
                function_name = tool_call["function"]["name"]
                arguments = tool_call["function"]["arguments"]
                
                tool_calls_log.append({"name": function_name, "args": arguments})
                
                # Execute tool via MCP
                tool_result = client.call_tool(function_name, arguments)
                tool_calls_log.append({"result": tool_result})
                
                # Add tool result to conversation
                messages.append(message)
                messages.append({
                    "role": "tool",
                    "content": json.dumps(tool_result),
                })
            
            # Second call to get final answer
            payload["messages"] = messages
            del payload["tools"] 
            
            final_response = requests.post(OLLAMA_URL, json=payload)
            final_json = final_response.json()
            return final_json.get("message", {}).get("content", "No content"), tool_calls_log
            
        return message.get("content", "No content"), tool_calls_log

    except Exception as e:
        return f"Error communicating with Ollama: {str(e)}", []
    finally:
        client.close()

def chat_with_openai(prompt, api_key, model="gpt-4o"):
    """
    Sends a prompt to OpenAI and handles tool calls via MCP.
    """
    client = get_mcp_client()
    try:
        mcp_tools = client.list_tools()
        openai_tools = [convert_mcp_tool_to_openai(t) for t in mcp_tools]

        openai_client = OpenAI(api_key=api_key)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        
        response = openai_client.chat.completions.create(
            model=model,
            messages=messages,
            tools=openai_tools
        )
        
        message = response.choices[0].message
        tool_calls = message.tool_calls
        tool_calls_log = []

        if tool_calls:
            messages.append(message)
            
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)
                
                tool_calls_log.append({"name": function_name, "args": arguments})
                
                # Execute tool via MCP
                tool_result = client.call_tool(function_name, arguments)
                tool_calls_log.append({"result": tool_result})
                
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": json.dumps(tool_result)
                })
            
            final_response = openai_client.chat.completions.create(
                model=model,
                messages=messages
            )
            return final_response.choices[0].message.content, tool_calls_log
            
        return message.content, tool_calls_log

    except Exception as e:
        return f"Error communicating with OpenAI: {str(e)}", []
    finally:
        client.close()
