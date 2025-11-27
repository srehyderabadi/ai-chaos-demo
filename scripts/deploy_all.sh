#!/bin/bash
set -e

SCRIPT_DIR=$(dirname "$0")

echo "Starting full deployment..."

"$SCRIPT_DIR/install_deps.sh"
"$SCRIPT_DIR/setup_k3d.sh"
"$SCRIPT_DIR/setup_observability.sh"
"$SCRIPT_DIR/setup_chaos.sh"
"$SCRIPT_DIR/setup_app.sh"
"$SCRIPT_DIR/setup_ai.sh"

echo "Full deployment complete!"
echo "Please follow DEMO_WALKTHROUGH.md to run the demo."
