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
├── test_grafana_connection.py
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
    ├── mcp_client.py
    └── grafana_mcp.py
```

## Architecture Diagram

```mermaid
flowchart LR
    %% Load‑test generates traffic against the demo app
    subgraph Load_Test
        k6[k6 Load Test] --> app[Podinfo Application]
    end

    %% Chaos experiment can disrupt the app at any time
    subgraph Chaos
        chaos[LitmusChaos Experiment] -.-> app
    end

    %% Monitoring stack: the app pushes metrics to Grafana, which are visualised in the UI
    subgraph Monitoring
        app --> grafana[Grafana Server]
        grafana --> ui[Streamlit UI - app.py]
    end

    %% AI analysis loop
    subgraph AI_Analysis
        ui -- User Query --> backend[Backend Logic]
        backend --> mcp_client[MCP Client]
        mcp_client -->|MCP Protocol| grafana_mcp[Grafana MCP Server]
        grafana_mcp -->|HTTP Query| grafana
    end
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

- **test_grafana_connection.py**:

  ```python
  import sys
  import os
  import json

  # Add the ai directory to sys.path
  sys.path.append(os.path.join(os.getcwd(), "ai"))

  from mcp_client import MCPClient

  def test_connection():
      print("Testing Grafana connection via MCP...")

      # Path to the MCP server script
      script_dir = os.path.join(os.getcwd(), "ai")
      mcp_script = os.path.join(script_dir, "grafana_mcp.py")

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
  ```

- **README.md**: Create a comprehensive README describing the demo (AI analyzing Chaos experiments using Ollama/Grafana/LitmusChaos). Include Prerequisites (Docker, K3D, Helm, Ollama, k6) and a Quick Start guide running `./scripts/deploy_all.sh`. Include a step to verify connectivity using `python3 test_grafana_connection.py`. Mention that the default model is `mistral-nemo` and explain how to use the AI Client via CLI (`./scripts/run_ai.sh`) or UI (`./scripts/run_ai.sh --ui`), including OpenAI support.
- **DEMO_WALKTHROUGH.md**: Create a step-by-step guide:
  1. Setup (`./scripts/deploy_all.sh`).
  2. Verify AI Connectivity (`python3 test_grafana_connection.py`).
  3. Baseline Traffic (`k6 run load/test.js`).
  4. Inject Chaos (`kubectl apply -f chaos/experiment.yaml`).
  5. AI Analysis (Run `./scripts/run_ai.sh "Analyze system status"` for CLI or `./scripts/run_ai.sh --ui` for Web UI).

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

- **scripts/run_ai.sh**:

  ```bash
  #!/bin/bash
  set -e

  # Get the project root directory (one level up from this script)
  PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

  # Change to the project root
  cd "$PROJECT_ROOT"

  VENV_DIR=".venv"

  # Check if venv exists
  if [ ! -d "$VENV_DIR" ]; then
      echo "Creating virtual environment..."
      python3 -m venv "$VENV_DIR"
      echo "Installing dependencies..."
      "$VENV_DIR/bin/pip" install -r requirements.txt
  else
      # Optional: Check if requirements are installed (simple check)
      if ! "$VENV_DIR/bin/pip" freeze | grep -q "requests"; then
           echo "Installing dependencies..."
           "$VENV_DIR/bin/pip" install -r requirements.txt
      fi
  fi

  # Activate venv
  source "$VENV_DIR/bin/activate"

  if [ "$1" == "--ui" ]; then
      echo "Starting Streamlit UI..."
      streamlit run ai/app.py
  else
      # Run the CLI client with arguments
      python3 ai/client.py "$@"
  fi
  ```

- **ai/app.py**:

  ```python
  import streamlit as st
  import os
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
          model = st.text_input("Model Name", value="mistral-nemo")
          st.info("Ensure Ollama is running locally.")
      else:
          api_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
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
  ```

- **ai/client.py**:

  ```python
  import sys
  import os
  import argparse

  # Add the current directory to sys.path to ensure we can import backend
  sys.path.append(os.path.dirname(os.path.abspath(__file__)))

  from backend import chat_with_ollama, chat_with_openai

  def main():
      parser = argparse.ArgumentParser(description="AI Chaos Observability Client")
      parser.add_argument("prompt", nargs="?", default="Check the request rate of the podinfo application.", help="The prompt to send to the AI")
      parser.add_argument("--provider", choices=["ollama", "openai"], default="ollama", help="The AI provider to use (default: ollama)")
      parser.add_argument("--model", help="The model to use (default: mistral-nemo for ollama, gpt-4o for openai)")

      args = parser.parse_args()

      print(f"User: {args.prompt}")
      print(f"Provider: {args.provider}")

      response = ""
      tool_logs = []

      if args.provider == "ollama":
          model = args.model if args.model else "mistral-nemo"
          print(f"Model: {model}")
          response, tool_logs = chat_with_ollama(args.prompt, model=model)
      elif args.provider == "openai":
          api_key = os.getenv("OPENAI_API_KEY")
          if not api_key:
              print("Error: OPENAI_API_KEY environment variable is not set.")
              sys.exit(1)
          model = args.model if args.model else "gpt-4o"
          print(f"Model: {model}")
          response, tool_logs = chat_with_openai(args.prompt, api_key, model=model)

      # Print tool execution logs
      for log in tool_logs:
          if "name" in log:
              print(f"AI is calling tool: {log['name']} with args: {log['args']}")
          if "result" in log:
              # Truncate result for display if too long
              result_str = str(log['result'])
              display_result = (result_str[:200] + '...') if len(result_str) > 200 else result_str
              print(f"Tool Result: {display_result}")

      print(f"\nAI: {response}")

  if __name__ == "__main__":
      main()
  ```

- **ai/mcp_client.py**:

  ```python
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
  ```

- **ai/grafana_mcp.py**:

  ```python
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
  ```

**Phase 4: Final Instructions**
Once created, instruct the user to run `pip install -r requirements.txt` and then `./scripts/deploy_all.sh` (or `.\scripts\deploy_all.ps1` on Windows) to start.
