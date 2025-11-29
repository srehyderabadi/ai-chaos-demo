# AI-powered Chaos Observability Demo

This repository contains a hands-on demo for "AI-powered Chaos Observability in Grafana". It demonstrates how to use AI (via Ollama and MCP) to analyze system behavior during chaos experiments (LitmusChaos) and load testing (k6) on a local Kubernetes cluster (K3D).

## Prerequisites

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

Ensure you have the following installed on your macOS machine:

- **Docker Desktop** (or Rancher Desktop): Required for running containers.
- **Homebrew**: Package manager for macOS.
- **Ollama**: For running local AI models. Install via `brew install ollama` or from [ollama.com](https://ollama.com).
- **K3D**: For creating a local Kubernetes cluster. Install via `brew install k3d`.
- **Helm**: For managing Kubernetes packages. Install via `brew install helm`.
- **Kubectl**: For interacting with the Kubernetes cluster. Install via `brew install kubectl`.
- **k6**: For running load tests. Install via `brew install k6`.
- **Python 3.11+**: For running the MCP server and AI client.

## Directory Structure

- `scripts/`: Contains setup and utility scripts for deploying the environment.
- `k8s/`: Kubernetes manifests for the sample application (Podinfo) and monitoring resources.
- `chaos/`: LitmusChaos experiment definitions.
- `load/`: k6 load testing scripts to simulate traffic.
- `ai/`: Python code for the MCP server (Grafana interface) and AI Client.

## AI Client Usage

You can interact with the AI SRE using either the Command Line Interface (CLI) or a Web UI (Streamlit).

**Option 1: CLI (Command Line)**

```bash
# Default (Ollama + Mistral-Nemo)
./scripts/run_ai.sh "Analyze the current system status."

# Use OpenAI (Requires OPENAI_API_KEY)
export OPENAI_API_KEY="sk-..."
./scripts/run_ai.sh "Analyze system health" --provider openai --model gpt-4o
```

**Option 2: Web UI (Streamlit)**

```bash
./scripts/run_ai.sh --ui
```

This will open a browser window where you can chat with the AI.

## Quick Start

1.  **Deploy Everything**:

    Run the deployment script to set up the cluster, install observability tools, chaos operator, and the application.

    ```bash
    ./scripts/deploy_all.sh
    ```

    This script will:

    - Check and install dependencies (Helm, etc.)
    - Create a K3D cluster named `ai-chaos-demo`
    - Install the Observability stack (Prometheus, Grafana)
    - Install the Litmus ChaosOperator
    - Deploy the sample application (Podinfo)
    - Pull the necessary Ollama model (`mistral-nemo`)

2.  **Verify Connectivity**:
    Ensure the AI backend can communicate with Grafana.

    ```bash
    python3 test_grafana_connection.py
    ```

    You should see `✅ Connection successful!`.

3.  **Run Demo**:
    Follow the detailed steps in `DEMO_WALKTHROUGH.md` to execute the chaos experiment and analyze it with AI.

## Notes

- **Chaos**: This demo uses the Litmus ChaosOperator in "Declarative" mode. We do not install the ChaosCenter UI to keep the resource footprint low.
- **AI**: Uses Ollama running locally. The default model is `mistral-nemo`. Ensure you have pulled it using `ollama pull mistral-nemo`.

## Troubleshooting

- **Ollama Slowness**: If the AI response is slow, ensure you have GPU acceleration enabled for Docker/Ollama. Alternatively, try a smaller model like `tinyllama` or `phi`.
- **Grafana Access**: If Grafana is not accessible at `http://localhost:3000`, check the service status: `kubectl get svc -n monitoring`. It should be exposed via a LoadBalancer (K3D).
- **Cluster Issues**: If the cluster is in a bad state, you can delete it with `k3d cluster delete ai-chaos-demo` and re-run `./scripts/deploy_all.sh`.
