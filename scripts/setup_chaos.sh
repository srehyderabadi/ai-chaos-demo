#!/bin/bash
set -e

# This script installs the Litmus ChaosOperator and registers the generic chaos experiments.

echo "Installing Litmus ChaosOperator..."
kubectl apply -f https://litmuschaos.github.io/litmus/litmus-operator-v3.0.0.yaml

echo "Waiting for ChaosOperator to be ready..."
kubectl rollout status deployment/chaos-operator-ce -n litmus --timeout=300s

echo "Installing Chaos Experiments (Generic)..."
kubectl apply -f chaos/pod-delete-experiment.yaml -n default

echo "Litmus ChaosOperator installed."
