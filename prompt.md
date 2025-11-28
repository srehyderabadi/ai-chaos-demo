Act as an AI Site Reliability Engineer (AI SRE). I need you to recreate a demo project called `ai-chaos-demo` for "AI-powered Chaos Observability".

**Phase 1: Environment Check**
First, ask me which Operating System I am using (Mac Intel, Mac M1/M2, Linux, or Windows).

- If Mac: Use `brew` for installations.
- If Linux: Use `apt-get` or `curl` for installations.
- If Windows: Use PowerShell for installations and script execution. Suggest `winget` or `choco` if needed.

**Phase 2: Project Structure**
**Common Structure (All OS):**

```text
ai-chaos-demo/
├── README.md
├── DEMO_WALKTHROUGH.md
├── requirements.txt
├── mcp-proxy-config.json
├── k8s/
│   ├── podinfo.yaml
│   ├── servicemonitor.yaml
│   ├── backend.yaml
│   └── grafana-ingress.yaml
├── chaos/
│   ├── experiment.yaml
│   └── pod-delete-experiment.yaml
├── load/
│   ├── test.js
│   └── healthy_load.js
├── scripts/
│   └── run_ai.sh
└── ai/
    ├── app.py
    ├── backend.py
    ├── client.py
    └── grafana_mcp.py
```

**If Mac/Linux:**
Add these scripts to `scripts/`:

```text
├── scripts/
│   ├── deploy_all.sh
│   ├── setup_k3d.sh
│   ├── setup_observability.sh
│   ├── setup_chaos.sh
│   ├── setup_app.sh
│   └── install_deps.sh
```

**If Windows:**
Add these scripts to `scripts/`:

```text
├── scripts/
│   ├── deploy_all.ps1
│   ├── setup_k3d.ps1
│   ├── setup_observability.ps1
│   ├── setup_chaos.ps1
│   ├── setup_app.ps1
│   └── install_deps.ps1
```

**Phase 3: File Content Generation**
Populate the files with the content below.

**1. Root Files**

- **requirements.txt**:
  ```text
  requests
  streamlit
  openai
  ```
- **mcp-proxy-config.json**:
  ```json
  {
    "mcpServers": {
      "grafana": {
        "command": "python3",
        "args": ["/absolute/path/to/ai-chaos-demo/ai/grafana_mcp.py"],
        "env": {
          "GRAFANA_URL": "http://localhost:3000",
          "GRAFANA_USER": "admin",
          "GRAFANA_PASS": "admin"
        }
      }
    }
  }
  ```
- **README.md**: Create a comprehensive README describing the demo (AI analyzing Chaos experiments using Ollama/Grafana/LitmusChaos). Include Prerequisites (Docker, K3D, Helm, Ollama, k6) and a Quick Start guide running `./scripts/deploy_all.sh`.
- **DEMO_WALKTHROUGH.md**: Create a step-by-step guide:
  1. Setup (`./scripts/deploy_all.sh`).
  2. Baseline Traffic (`k6 run load/test.js`).
  3. Inject Chaos (`kubectl apply -f chaos/experiment.yaml`).
  4. AI Analysis (Run `streamlit run ai/app.py` and ask "Analyze system status").

**2. Scripts (Make them executable with `chmod +x`)**

- **scripts/deploy_all.sh**: Orchestrate the deployment: run `install_deps.sh`, `setup_k3d.sh`, `setup_observability.sh`, `setup_chaos.sh`, `setup_app.sh`.
- **scripts/setup_k3d.sh**: Create a cluster `k3d cluster create ai-chaos-demo -p "80:80@loadbalancer" --agents 2`.
- **scripts/setup_observability.sh**: Install Prometheus/Grafana stack using Helm (`prometheus-community/kube-prometheus-stack`).
- **scripts/setup_chaos.sh**: Install LitmusChaos Operator (version 3.x or 2.x compatible) using Helm.
- **scripts/setup_app.sh**: Apply manifests from `k8s/`.
- **scripts/install_deps.sh**: Check and install dependencies (helm, kubectl, k3d, k6, ollama) based on the OS selected in Phase 1.

**3. Windows Scripts (scripts/\*.ps1)**

If the user selects Windows, generate these PowerShell equivalents:

- **scripts/deploy_all.ps1**: Orchestrate the deployment: run `install_deps.ps1`, `setup_k3d.ps1`, `setup_observability.ps1`, `setup_chaos.ps1`, `setup_app.ps1`.
- **scripts/setup_k3d.ps1**: `k3d cluster create ai-chaos-demo -p "80:80@loadbalancer" --agents 2`.
- **scripts/setup_observability.ps1**: Install Prometheus/Grafana stack using Helm.
- **scripts/setup_chaos.ps1**: Install LitmusChaos Operator using Helm.
- **scripts/setup_app.ps1**: Apply manifests from `k8s/`.
- **scripts/install_deps.ps1**: Check for `helm`, `kubectl`, `k3d`, `k6`, `ollama`. Suggest `winget` or `choco` if missing.

**3. Kubernetes Manifests (k8s/)**

- **podinfo.yaml**: Deployment and Service for `stefanprodan/podinfo`.
- **backend.yaml**: A dummy backend service (nginx or similar) to test chaos against.
- **servicemonitor.yaml**: ServiceMonitor to scrape metrics from Podinfo.
- **grafana-ingress.yaml**: Ingress for Grafana (optional, or rely on port-forward).

**4. Chaos Experiments (chaos/)**

- **experiment.yaml**: A `ChaosEngine` and `ChaosExperiment` definition for `pod-delete` targeting the `backend` or `podinfo` app.

**5. Load Testing (load/)**

- **test.js**: A k6 script that hits `http://localhost` with a ramp-up and steady state to generate traffic.

**6. AI Logic (ai/)**

- **ai/app.py**:

  ```python
  import streamlit as st
  from backend import chat_with_ollama, chat_with_openai

  # Streamlit App Configuration
  st.set_page_config(page_title="MCP Client", page_icon="🤖")

  st.title("🤖 AI Chaos Observability Client")
  st.markdown("Ask questions about your system's health, and the AI will query Grafana to answer.")

  # Sidebar Configuration
  with st.sidebar:
      st.header("Configuration")
      provider = st.radio("Select AI Provider", ["Ollama (Local)", "OpenAI (Cloud)"])

      api_key = ""
      model = ""

      if provider == "Ollama (Local)":
          model = st.text_input("Model Name", value="llama3.1")
          st.info("Ensure Ollama is running locally.")
      else:
          api_key = st.text_input("OpenAI API Key", type="password")
          model = st.text_input("Model Name", value="gpt-4o")
          if not api_key:
              st.warning("Please enter your OpenAI API Key.")

  # Chat Interface
  if "messages" not in st.session_state:
      st.session_state.messages = []

  # Display chat history
  for message in st.session_state.messages:
      with st.chat_message(message["role"]):
          st.markdown(message["content"])

  # Handle user input
  if prompt := st.chat_input("Analyze the system status..."):
      # Add user message to chat history
      st.session_state.messages.append({"role": "user", "content": prompt})
      with st.chat_message("user"):
          st.markdown(prompt)

      # Generate AI response
      with st.chat_message("assistant"):
          with st.spinner("Analyzing system metrics..."):
              response_text = ""
              tool_logs = []

              if provider == "Ollama (Local)":
                  response_text, tool_logs = chat_with_ollama(prompt, model=model)
              else:
                  if not api_key:
                      st.error("API Key required for OpenAI.")
                      st.stop()
                  response_text, tool_logs = chat_with_openai(prompt, api_key, model=model)

              # Display Tool Logs in Expander
              if tool_logs:
                  with st.expander("🛠️ Debug: Tool Execution Logs"):
                      for log in tool_logs:
                          if "args" in log:
                              st.write(f"**Calling Tool:** `{log['name']}`")
                              st.json(log['args'])
                          elif "result" in log:
                              st.write("**Result:**")
                              st.json(log['result'])
                              st.divider()

              st.markdown(response_text)
              st.session_state.messages.append({"role": "assistant", "content": response_text})
  ```

- **ai/backend.py**:

  ```python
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
      if tool_name == "query_metrics":
          return query_metrics(arguments.get("query"))
      return {"status": "error", "message": f"Unknown tool: {tool_name}"}

  def chat_with_ollama(prompt, model="llama3.1"):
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
  ```

- **ai/grafana_mcp.py**:

  ```python
  import sys
  import json
  import requests
  import os

  # Configuration
  GRAFANA_URL = os.getenv("GRAFANA_URL", "http://localhost:3000")
  GRAFANA_USER = os.getenv("GRAFANA_USER", "admin")
  GRAFANA_PASS = os.getenv("GRAFANA_PASS", "admin")

  def query_prometheus(query):
      """
      Query Prometheus datasource in Grafana.
      """
      url = f"{GRAFANA_URL}/api/datasources/proxy/1/api/v1/query" # Assuming DS ID 1 is Prometheus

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
      if tool_name == "query_metrics":
          return query_prometheus(arguments["query"])
      return {"error": "Tool not found"}

  def main():
      """
      Main loop for the MCP server.
      Reads JSON-RPC requests from stdin and writes responses to stdout.
      """
      while True:
          try:
              line = sys.stdin.readline()
              if not line:
                  break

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
              else:
                  continue

              sys.stdout.write(json.dumps(response) + "\n")
              sys.stdout.flush()

          except Exception as e:
              sys.stderr.write(f"Error: {e}\n")
              sys.stderr.flush()

  if __name__ == "__main__":
      main()
  ```

**Phase 4: Final Instructions**
Once created, instruct the user to run `pip install -r requirements.txt` and then `./scripts/deploy_all.sh` (or `.\scripts\deploy_all.ps1` on Windows) to start.
