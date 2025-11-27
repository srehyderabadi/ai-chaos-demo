#!/bin/bash
set -e

MODEL="llama3.1"

echo "Pulling Ollama model $MODEL..."
ollama pull $MODEL

echo "Model $MODEL pulled successfully."
