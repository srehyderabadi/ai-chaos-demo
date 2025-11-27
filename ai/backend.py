import requests
import json
import os
from openai import OpenAI

# Configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
GRAFANA_URL = os.getenv("GRAFANA_URL", "http://localhost:3000")
GRAFANA_USER = os.getenv("GRAFANA_USER", "admin")
GRAFANA_PASS = os.getenv("GRAFANA_PASS", "admin")

SYSTEM_PROMPT = """You are an expert SRE (Site Reliability Engineer) assistant. 
Your goal is to detect anomalies in the system, specifically availability drops and error spikes.
You have access to a tool called 'query_metrics' to query Grafana. 

When asked to analyze the system:
1. **Time Range**: If the user specifies a time range (e.g., "last 10 minutes"), adjust your PromQL queries accordingly (e.g., use `[10m]` instead of `[1m]`).
2. **Queries**: 
   - Always group by **Service** (`app` label) and **Status**.
   - Rate Query: `sum by (app, status) (rate(http_requests_total[1m]))`
   - Count Query: `sum by (app, status) (increase(http_requests_total[<time_range>]))`
3. **Analysis**:
   - **Healthy**: Service has mostly 200 status codes.
   - **Anomaly**: Service has 5xx or 4xx status codes.
   - **Comparison**: Compare the health of different services (e.g., "Frontend is healthy, but Payments is failing").
4. If you see non-200 status codes, report them immediately as a **CRITICAL ANOMALY** for that specific service."""

def query_metrics(query):
    """
    Queries Grafana Prometheus datasource using the proxy API.
    
    Args:
        query (str): The PromQL query to execute.
        
    Returns:
        dict: The JSON response from Grafana containing the query results or an error message.
    """
    url = f"{GRAFANA_URL}/api/datasources/proxy/1/api/v1/query"
    params = {"query": query}
    try:
        response = requests.get(url, auth=(GRAFANA_USER, GRAFANA_PASS), params=params)
        response.raise_for_status()
        return {"status": "success", "data": response.json()["data"]}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def run_mcp_tool(tool_name, arguments):
    """
    Executes a specific MCP tool.
    
    Args:
        tool_name (str): The name of the tool to run.
        arguments (dict): The arguments to pass to the tool.
        
    Returns:
        dict: The result of the tool execution.
    """
    if tool_name == "query_metrics":
        return query_metrics(arguments.get("query"))
    return {"status": "error", "message": f"Unknown tool: {tool_name}"}

def chat_with_ollama(prompt, model="llama3.1"):
    """
    Sends a prompt to Ollama and handles tool calls.
    
    Args:
        prompt (str): The user's input prompt.
        model (str): The Ollama model to use.
        
    Returns:
        tuple: A tuple containing the final response text (str) and a log of tool calls (list).
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "query_metrics",
                    "description": "Query Grafana metrics using PromQL",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The PromQL query to execute"
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
        ]
    }
    
    try:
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
                
                tool_result = run_mcp_tool(function_name, arguments)
                tool_calls_log.append({"result": tool_result})
                
                # Add tool result to conversation
                messages.append(message)
                messages.append({
                    "role": "tool",
                    "content": json.dumps(tool_result),
                })
            
            # Second call to get final answer
            payload["messages"] = messages
            del payload["tools"] # Remove tools for final response to avoid loops
            
            final_response = requests.post(OLLAMA_URL, json=payload)
            final_json = final_response.json()
            return final_json.get("message", {}).get("content", "No content"), tool_calls_log
            
        return message.get("content", "No content"), tool_calls_log

    except Exception as e:
        return f"Error communicating with Ollama: {str(e)}", []

def chat_with_openai(prompt, api_key, model="gpt-4o"):
    """
    Sends a prompt to OpenAI and handles tool calls.
    
    Args:
        prompt (str): The user's input prompt.
        api_key (str): The OpenAI API key.
        model (str): The OpenAI model to use.
        
    Returns:
        tuple: A tuple containing the final response text (str) and a log of tool calls (list).
    """
    client = OpenAI(api_key=api_key)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "query_metrics",
                "description": "Query Grafana metrics using PromQL",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The PromQL query to execute"
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    ]

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools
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
                
                tool_result = run_mcp_tool(function_name, arguments)
                tool_calls_log.append({"result": tool_result})
                
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": json.dumps(tool_result)
                })
            
            final_response = client.chat.completions.create(
                model=model,
                messages=messages
            )
            return final_response.choices[0].message.content, tool_calls_log
            
        return message.content, tool_calls_log

    except Exception as e:
        return f"Error communicating with OpenAI: {str(e)}", []
