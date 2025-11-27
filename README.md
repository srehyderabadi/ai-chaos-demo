# AI-powered Chaos Observability Demo

This repository contains a hands-on demo for "AI-powered Chaos Observability in Grafana". It demonstrates how to use AI (via Ollama and MCP) to analyze system behavior during chaos experiments (LitmusChaos) and load testing (k6) on a local Kubernetes cluster (K3D).

## Prerequisites

Ensure you have the following installed on your macOS machine:

- **Docker Desktop** (or Rancher Desktop)
- **Homebrew**
- **Ollama** (for local AI models)
- **K3D** (for local Kubernetes)
- **Helm** (for package management)
- **Kubectl** (for cluster interaction)
- **k6** (for load testing)
- **Python 3.11+** (for MCP server)

## Directory Structure

- `scripts/`: Setup and utility scripts.
- `k8s/`: Kubernetes manifests for the sample application.
- `chaos/`: LitmusChaos experiments.
- `load/`: k6 load testing scripts.
- `ai/`: MCP server and AI client code.

## Quick Start

1.  **Install Dependencies**:

    ```bash
    ./scripts/install_deps.sh
    ```

2.  **Start Cluster**:

    ```bash
    ./scripts/start_cluster.sh
    ```

3.  **Deploy Stack (Observability + App + Chaos)**:

    ```bash
    ./scripts/deploy_stack.sh
    ```

4.  **Run Demo**:
    Follow the steps in `DEMO_WALKTHROUGH.md`.

## Notes

- **Chaos**: This demo uses the Litmus ChaosOperator in "Declarative" mode. No ChaosCenter UI is installed to keep the footprint light.
- **AI**: Uses Ollama running locally. Ensure you have pulled the model (`ollama pull llama3.1`).
