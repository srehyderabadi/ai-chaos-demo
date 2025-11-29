Act as an AI Site Reliability Engineer (AI SRE). Create a foundational project called `ai-chaos-demo` for "AI-powered Chaos Observability".

**Goal**: Build a local demo where an AI (Ollama or OpenAI) analyzes Kubernetes system metrics (Grafana/Prometheus) during a Chaos Experiment (LitmusChaos).

### Phase 1: Environment & OS

Ask the user for their OS (Mac, Linux, or Windows).

- **Mac/Linux**: Generate `bash` scripts in `scripts/`.
- **Windows**: Generate `PowerShell` scripts in `scripts/`.

### Phase 2: Project Structure

Create this folder structure:

```text
ai-chaos-demo/
├── k8s/          # Manifests (Podinfo app, ServiceMonitor, Ingress)
├── chaos/        # LitmusChaos experiments (Pod Delete)
├── load/         # k6 load test scripts
├── scripts/      # Setup and deployment scripts (install_deps, setup_k3d, etc.)
├── ai/           # Python AI client code
│   ├── app.py    # Streamlit UI
│   ├── client.py # CLI Tool
│   └── backend.py# Core logic (LLM + Grafana Tool)
├── requirements.txt
└── README.md
```

### Phase 3: Implementation Requirements

**1. Infrastructure Scripts (`scripts/`)**
Create scripts to:

- Check/Install dependencies: `docker`, `k3d`, `helm`, `kubectl`, `ollama`, `k6`.
- Create a K3D cluster with port 80/443 exposed.
- Install **kube-prometheus-stack** (Prometheus + Grafana) via Helm.
- Install **LitmusChaos** via Helm.
- Deploy the app manifests.

**2. Kubernetes Resources (`k8s/` & `chaos/`)**

- Deploy `stefanprodan/podinfo` as the sample app.
- Create a `ServiceMonitor` to scrape Podinfo metrics.
- Create a `ChaosEngine` experiment to randomly kill Podinfo pods.

**3. AI Logic (`ai/`)**

- **Tech Stack**: Python, Streamlit, OpenAI SDK (compatible with Ollama).
- **Core Logic (`backend.py`)**:
  - Implement a function `query_metrics(promql_query)` that queries the Grafana API.
  - Implement a System Prompt that guides the AI to:
    1.  Translate user questions to PromQL (checking error rates and availability).
    2.  Analyze results (Ignore zero errors; Flag availability < spec as CRITICAL).
- **UI (`app.py`)**: A simple Streamlit interface to select Provider (Ollama/OpenAI), Model, and chat with the AI.
- **CLI (`client.py`)**: A command-line equivalent.

**4. Documentation**

- **README.md**: Setup instructions (`./scripts/deploy_all.sh`) and usage guide.
