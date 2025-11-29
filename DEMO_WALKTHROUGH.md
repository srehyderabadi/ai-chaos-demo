# AI-powered Chaos Observability Demo Walkthrough

This guide provides step-by-step instructions to present the "AI-powered Chaos Observability in Grafana" demo.

## Phase 1: Setup (Pre-Demo)

Run the following command to set up the entire environment (Cluster, Observability, App, AI). This may take a few minutes.

```bash
./scripts/deploy_all.sh
```

**Verify Access:**

- **Grafana**: [http://localhost:3000](http://localhost:3000) (User: `admin`, Password: `admin`)

## Architecture Diagram

```mermaid
flowchart LR
    %% Load‑test generates traffic against the demo app
    subgraph Load_Test
        k6[k6 Load Test] --> app[Podinfo Application]
    end

    %% Chaos experiment can disrupt the app at any time
    subgraph Chaos
        chaos[LitmusChaos Experiment] -.-> app
    end

    %% Monitoring stack: the app pushes metrics to Grafana, which are visualised in the UI
    subgraph Monitoring
        app --> grafana[Grafana Server]
        grafana --> ui[Streamlit UI - app.py]
    end

    %% AI analysis loop
    subgraph AI_Analysis
        ui -- User Query --> backend[Backend Logic]
        backend --> mcp_client[MCP Client]
        mcp_client -->|MCP Protocol| grafana_mcp[Grafana MCP Server]
        grafana_mcp -->|HTTP Query| grafana
    end
```

- **Podinfo (Frontend)**: [http://localhost](http://localhost)
- **Backend API**: [http://localhost/backend](http://localhost/backend)

**Verify AI Connectivity:**

Run the test script to confirm the AI backend can query Grafana:

```bash
python3 test_grafana_connection.py
```

_(Expected: `✅ Connection successful!`)_

**Prepare Grafana Dashboard:**

1.  Log in to Grafana at [http://localhost:3000](http://localhost:3000).
2.  Go to **Dashboards** -> **New** -> **Import**.
3.  Import the Podinfo dashboard (ID `14443`) or create a new dashboard with a panel querying `rate(http_requests_total[1m])` to visualize traffic.

## Phase 2: The Demo

### Step 1: Baseline Traffic

Start the load test to generate baseline traffic. This simulates users accessing the application.

```bash
k6 run load/test.js
```

_Action: Show the Grafana dashboard. You should see a steady stream of requests (approx 20 RPS) and a high success rate._

### Step 2: Inject Chaos

While the load test is running, inject a chaos experiment (Pod Delete). This will randomly kill pods in the backend deployment.

```bash
kubectl apply -f chaos/experiment.yaml
```

_Action: Watch the Grafana dashboard. You should see a dip in success rate, a spike in 500 errors, or increased latency._

### Step 5: AI Analysis

Now, act as the SRE who needs to understand what happened. Run the AI client to analyze the system.

**Option A: CLI Client**

```bash
./scripts/run_ai.sh "Analyze the current system status. Are there any anomalies?"
```

**Option B: OpenAI Provider (CLI)**

```bash
export OPENAI_API_KEY="sk-..."
./scripts/run_ai.sh "Analyze the current system status." --provider openai
```

**Option C: Streamlit UI**

```bash
./scripts/run_ai.sh --ui
```

_Open the UI in your browser and type the prompt there._

**What happens:**

1.  The AI Client sends the prompt to Ollama.
2.  Ollama recognizes the need for data and calls the `query_metrics` tool.
3.  The MCP Server (running locally) queries Grafana/Prometheus.
4.  The metrics are returned to Ollama.
5.  Ollama interprets the data and explains that there was a drop in traffic or availability, identifying the anomaly.

### Effective Demo Prompts

Use these prompts to demonstrate the AI's capabilities during the chaos experiment:

1.  **General Health Check**:

    > "How is the system health right now? Are there any anomalies?"
    > _(Expected: Reports critical availability issue with backend replicas)_

2.  **Availability Specific**:

    > "Are all backend replicas running? Compare available vs spec."
    > _(Expected: Explicitly states "Backend: 1/2 replicas available")_

3.  **Root Cause Analysis**:

    > "Why is the backend service failing? Check for errors and availability."
    > _(Expected: Identifies that while error rates might be low (if traffic is low), the pod count is insufficient)_

4.  **Traffic & Impact**:
    > "Is there any downtime or error spike in the last 5 minutes?"
    > _(Expected: Reports the 500 errors if traffic was hitting the dying pods, or the lack of availability)_

### Step 4: Cleanup

To reset the environment for another run or to clean up resources:

```bash
# Delete the chaos experiment to stop it
kubectl delete -f chaos/experiment.yaml

# Or destroy the entire cluster
k3d cluster delete ai-chaos-demo
```

## Troubleshooting

- **Ollama**: If Ollama is slow, ensure you have a GPU enabled or use a smaller model (`tinyllama`). Default model is `mistral-nemo`.
- **Grafana**: If Grafana is not accessible, check `kubectl get svc -n monitoring` to ensure the LoadBalancer IP is assigned.
