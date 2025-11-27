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
├── k8s/
│   ├── podinfo.yaml
│   ├── servicemonitor.yaml
│   ├── backend.yaml
│   └── grafana-ingress.yaml
├── chaos/
│   ├── experiment.yaml
│   └── pod-delete-experiment.yaml
├── load/
│   └── test.js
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

  st.set_page_config(page_title="MCP Client", page_icon="🤖")
  st.title("🤖 AI Chaos Observability Client")

  with st.sidebar:
      provider = st.radio("Select AI Provider", ["Ollama (Local)", "OpenAI (Cloud)"])
      if provider == "Ollama (Local)":
          model = st.text_input("Model Name", value="llama3.1")
      else:
          api_key = st.text_input("OpenAI API Key", type="password")
          model = st.text_input("Model Name", value="gpt-4o")

  if prompt := st.chat_input("Analyze the system status..."):
      with st.chat_message("user"):
          st.markdown(prompt)
      with st.chat_message("assistant"):
          if provider == "Ollama (Local)":
              response, logs = chat_with_ollama(prompt, model=model)
          else:
              response, logs = chat_with_openai(prompt, api_key, model=model)
          st.markdown(response)
  ```

- **ai/backend.py**: Implement `chat_with_ollama` and `chat_with_openai`.

  - Define a `SYSTEM_PROMPT` instructing the AI to be an SRE and use `query_metrics`.
  - Implement `query_metrics(query)` to hit Grafana API (`http://localhost:3000/api/datasources/proxy/1/api/v1/query`).
  - Implement the tool calling loop for Ollama (using JSON mode or raw tool calls) and OpenAI (using `tools` param).

- **ai/grafana_mcp.py**: Implement a basic MCP server class that exposes `query_metrics` via stdio (JSON-RPC) for future extensibility.

**Phase 4: Final Instructions**
Once created, instruct the user to run `pip install -r requirements.txt` and then `./scripts/deploy_all.sh` (or `.\scripts\deploy_all.ps1` on Windows) to start.
