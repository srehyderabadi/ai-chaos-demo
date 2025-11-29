#!/bin/bash
set -e

# This script creates a local K3D cluster with port mappings for the application and Grafana.

CLUSTER_NAME="ai-chaos-demo"

if k3d cluster list | grep -q "$CLUSTER_NAME"; then
    echo "Cluster $CLUSTER_NAME already exists."
    read -p "Do you want to delete it and recreate? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Deleting cluster $CLUSTER_NAME..."
        k3d cluster delete "$CLUSTER_NAME"
    else
        echo "Skipping cluster creation..."
        exit 0
    fi
fi

echo "Creating K3D cluster $CLUSTER_NAME..."
# Map port 8080 to 80 (App) and 3000 to 3000 (Grafana via NodePort/LoadBalancer later)
k3d cluster create "$CLUSTER_NAME" \
    -p "80:80@loadbalancer" \
    --agents 2

echo "Cluster created. Context set to k3d-$CLUSTER_NAME."
