#!/bin/bash
set -e

echo "Adding Prometheus Community Helm Repo..."
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

echo "Installing kube-prometheus-stack..."
# We disable the default Grafana service to create our own NodePort/LoadBalancer or just patch it.
# For K3D with -p "3000:3000@loadbalancer", we want Grafana service to be LoadBalancer on port 3000.
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace \
  --version 79.8.2 \
  --set grafana.service.type=LoadBalancer \
  --set grafana.service.port=3000 \
  --set grafana.adminPassword=admin

echo "Waiting for Grafana to be ready..."
kubectl rollout status deployment/monitoring-grafana -n monitoring --timeout=300s

echo "Observability stack installed. Grafana should be accessible at http://localhost:3000 (user: admin, pass: admin)"
