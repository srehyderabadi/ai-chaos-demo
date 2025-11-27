#!/bin/bash
set -e

echo "Deploying Podinfo application..."
kubectl apply -f k8s/podinfo.yaml

echo "Waiting for Podinfo to be ready..."
kubectl rollout status deployment/podinfo -n default --timeout=300s

echo "Podinfo deployed. Accessible at http://localhost:8080 (via K3D LoadBalancer)"
