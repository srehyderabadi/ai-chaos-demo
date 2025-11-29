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
    # Check for both requests (base) and streamlit (UI) to ensure all deps are present
    if ! "$VENV_DIR/bin/pip" freeze | grep -q "requests" || ! "$VENV_DIR/bin/pip" freeze | grep -q "streamlit"; then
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
