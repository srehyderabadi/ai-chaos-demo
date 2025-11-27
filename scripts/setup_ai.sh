#!/bin/bash
set -e

# This script ensures the required Ollama model is pulled locally.

MODEL="llama3.1"

echo "Pulling Ollama model $MODEL..."
ollama pull $MODEL

echo "Model $MODEL pulled successfully."
