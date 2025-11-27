#!/bin/bash
set -e

# This script orchestrates the full deployment of the demo environment.
# It calls other scripts in the correct order to set up K3D, Observability, Chaos, App, and AI.

SCRIPT_DIR=$(dirname "$0")

echo "Starting full deployment..."

# 1. Install Dependencies
"$SCRIPT_DIR/install_deps.sh"

# 2. Create K3D Cluster
"$SCRIPT_DIR/setup_k3d.sh"

# 3. Install Observability Stack (Prometheus/Grafana)
"$SCRIPT_DIR/setup_observability.sh"

# 4. Install Litmus Chaos Operator
"$SCRIPT_DIR/setup_chaos.sh"

# 5. Deploy Sample Application (Podinfo)
"$SCRIPT_DIR/setup_app.sh"

# 6. Setup AI (Pull Ollama Model)
"$SCRIPT_DIR/setup_ai.sh"

echo "Full deployment complete!"
echo "Please follow DEMO_WALKTHROUGH.md to run the demo."
