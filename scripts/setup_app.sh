#!/bin/bash
set -e

# This script deploys the sample application (Podinfo) and its monitoring configuration.

echo "Deploying Podinfo application..."
kubectl apply -f k8s/podinfo.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/servicemonitor.yaml

echo "Waiting for Podinfo to be ready..."
kubectl rollout status deployment/podinfo -n default --timeout=300s

echo "Podinfo deployed. Accessible at http://localhost:8080 (via K3D LoadBalancer)"
