# AI-powered Chaos Observability Demo Walkthrough

This guide provides step-by-step instructions to present the "AI-powered Chaos Observability in Grafana" demo.

## Phase 1: Setup (Pre-Demo)

Run the following command to set up the entire environment (Cluster, Observability, App, AI):

```bash
./scripts/deploy_all.sh
```

**Verify Access:**
- **Grafana**: [http://localhost:3000](http://localhost:3000) (admin/admin)
- **Podinfo App**: [http://localhost:8080](http://localhost:8080)

**Prepare Grafana:**
1.  Log in to Grafana.
2.  Go to **Dashboards** -> **New** -> **Import**.
3.  Import ID `14443` (Podinfo) or just create a simple panel querying `rate(http_requests_total[1m])`.

## Phase 2: The Demo

### Step 1: Baseline Traffic
Start the load test to generate baseline traffic.

```bash
k6 run load/test.js
```

*Show the Grafana dashboard. You should see a steady stream of requests (approx 20 RPS).*

### Step 2: Inject Chaos
While the load test is running, inject a chaos experiment (Pod Delete).

```bash
kubectl apply -f chaos/experiment.yaml
```

*Watch the Grafana dashboard. You should see a dip in success rate or a spike in errors/latency.*

### Step 3: AI Analysis
Now, act as the SRE who needs to understand what happened. Run the AI client.

```bash
python3 ai/client.py "Analyze the current system status. Are there any anomalies in the http request rates?"
```

**What happens:**
1.  The AI Client sends the prompt to Ollama.
2.  Ollama decides to call the `query_metrics` tool.
3.  The MCP Server queries Grafana.
4.  The metrics are returned to Ollama.
5.  Ollama interprets the data and explains that there was a drop in traffic or availability.

### Step 4: Cleanup
To reset the environment:

```bash
kubectl delete -f chaos/experiment.yaml
# Or destroy the cluster
k3d cluster delete ai-chaos-demo
```

## Troubleshooting
- If Ollama is slow, ensure you have a GPU enabled or use a smaller model (`tinyllama`).
- If Grafana is not accessible, check `kubectl get svc -n monitoring`.
