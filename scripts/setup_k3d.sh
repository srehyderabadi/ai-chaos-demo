#!/bin/bash
set -e

CLUSTER_NAME="ai-chaos-demo"

if k3d cluster list | grep -q "$CLUSTER_NAME"; then
    echo "Cluster $CLUSTER_NAME already exists. Deleting it..."
    k3d cluster delete "$CLUSTER_NAME"
fi

echo "Creating K3D cluster $CLUSTER_NAME..."
# Map port 8080 to 80 (App) and 3000 to 3000 (Grafana via NodePort/LoadBalancer later)
k3d cluster create "$CLUSTER_NAME" \
    -p "8080:80@loadbalancer" \
    -p "3000:3000@loadbalancer" \
    --agents 2

echo "Cluster created. Context set to k3d-$CLUSTER_NAME."
