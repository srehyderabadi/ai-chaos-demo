#!/bin/bash
set -e

echo "Checking dependencies..."

if ! command -v brew &> /dev/null; then
    echo "Homebrew not found. Please install it first."
    exit 1
fi

dependencies=(
    "k3d"
    "helm"
    "kubectl"
    "k6"
    "ollama"
    "python@3.11"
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
python3 -m venv .venv
source .venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Setup complete. To run AI scripts, activate the venv: source .venv/bin/activate"
