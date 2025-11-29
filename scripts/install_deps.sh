#!/bin/bash
set -e

# This script checks for necessary system dependencies and installs them via Homebrew if missing.
# It also sets up a Python virtual environment for the AI client.

echo "Checking dependencies..."

if ! command -v brew &> /dev/null; then
    echo "Homebrew not found. Please install it first."
    exit 1
fi

dependencies=(
    "k3d"       # Local Kubernetes
    "helm"      # Package Manager
    "kubectl"   # CLI for K8s
    "k6"        # Load Testing
    "ollama"    # Local AI
    "python@3.11" # Python for MCP
)

for dep in "${dependencies[@]}"; do
    if ! brew list "$dep" &> /dev/null; then
        echo "Installing $dep..."
        brew install "$dep"
    else
        echo "$dep is already installed."
    fi
done

echo "Dependencies check complete."

echo "Setting up Python virtual environment..."

# Check if venv exists but is broken (e.g. moved directory)
if [ -d ".venv" ]; then
    if ! .venv/bin/pip --version &> /dev/null; then
        echo "Virtual environment appears broken. Recreating..."
        rm -rf .venv
    fi
fi

python3 -m venv .venv
source .venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Setup complete. To run AI scripts, activate the venv: source .venv/bin/activate"
