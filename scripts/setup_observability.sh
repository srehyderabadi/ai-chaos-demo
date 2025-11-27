#!/bin/bash
set -e

# This script installs the kube-prometheus-stack (Prometheus + Grafana) via Helm.
# It configures Grafana to be accessible via a LoadBalancer/Ingress.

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
  --set grafana.service.type=ClusterIP \
  --set grafana.adminPassword=admin \
  --set "grafana.grafana\.ini.server.root_url=%(protocol)s://%(domain)s:%(http_port)s/grafana/" \
  --set "grafana.grafana\.ini.server.serve_from_sub_path=true"

echo "Applying Grafana Ingress..."
kubectl apply -f k8s/grafana-ingress.yaml

echo "Waiting for Grafana to be ready..."
kubectl rollout status deployment/monitoring-grafana -n monitoring --timeout=300s

echo "Observability stack installed. Grafana should be accessible at http://localhost:3000 (user: admin, pass: admin)"
