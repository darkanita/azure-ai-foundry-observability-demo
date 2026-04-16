# Azure AI Foundry — Observability Demo

End-to-end demo showcasing observability capabilities in **Microsoft Foundry** (Azure AI Foundry new experiences). Built from the [official Microsoft documentation](https://github.com/MicrosoftDocs/azure-ai-docs/tree/main/articles/foundry/observability/how-to).

## What This Demo Covers

| Step | Script | Feature | Status |
|------|--------|---------|--------|
| 0 | `00_validate_environment.py` | Preflight checks | — |
| 1 | `01_create_agent_and_trace.py` | Client-side tracing with OpenTelemetry → Azure Monitor | **Preview** |
| 2 | `02_view_monitoring_guide.py` | Monitoring Dashboard walkthrough (portal) | **Preview** |
| 3 | `03_setup_continuous_evaluation.py` | Continuous evaluation rules | **Preview** |
| 4 | `04_run_batch_evaluation.py` | Batch agent evaluation with built-in evaluators | **GA** |

### Key Observability Features Demonstrated

- **Tracing**: Client-side OpenTelemetry instrumentation with GenAI semantic conventions
- **Trace Propagation**: W3C Trace Context across client and server spans
- **Content Recording**: Capture prompts, responses, and tool arguments in traces
- **Monitoring Dashboard**: Token usage, latency, success rates, evaluation metrics
- **Continuous Evaluation**: Auto-evaluate agent responses with built-in evaluators
- **Batch Evaluation**: Run evaluations with Task Adherence, Coherence, and Violence evaluators

---

## Prerequisites

### Azure Resources

1. **Azure AI Foundry Project** — [Create a project](https://learn.microsoft.com/azure/ai-studio/how-to/create-projects)
2. **Azure OpenAI Deployment** — Deploy a GPT model (e.g., `gpt-4o`) in your project
3. **Application Insights** — Connected to your Foundry project ([setup guide](https://learn.microsoft.com/azure/ai-studio/how-to/develop/trace-local-sdk))

### RBAC Permissions

| Role | Scope | Required For |
|------|-------|--------------|
| **Contributor** | Foundry project | Agent creation, tracing |
| **Log Analytics Reader** | Application Insights | Viewing traces and logs |
| **Azure AI User** | Foundry project (managed identity) | Continuous evaluation |

### Connect Application Insights (Portal)

1. Go to **ai.azure.com** → Open your project
2. Navigate to **Agents** → **Traces**
3. Click **Connect** → Select or create an Application Insights resource
4. Confirm the connection succeeds

### Local Setup

- **Python 3.9+**
- **Azure CLI** — [Install](https://learn.microsoft.com/cli/azure/install-azure-cli) and run `az login`

---

## Quick Start

```powershell
# 1. Clone/navigate to this directory
cd DemoObservability

# 2. Create a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.template .env
# Edit .env with your Foundry project endpoint and model name

# 5. Validate environment
python 00_validate_environment.py

# 6. Run the demo steps in order
python 01_create_agent_and_trace.py
python 02_view_monitoring_guide.py
python 03_setup_continuous_evaluation.py
python 04_run_batch_evaluation.py
```

---

## Demo Flow (Partner Presentation)

### 🔹 Step 0 — Environment Validation
Run `00_validate_environment.py` to verify all prerequisites are in place.

### 🔹 Step 1 — Agent Tracing (3-5 min)
Run `01_create_agent_and_trace.py`:
- Creates an AI agent with rich instructions
- Runs a **multi-turn conversation** (3 turns)
- Sends client-side traces to Azure Monitor via OpenTelemetry
- **Show in portal**: Foundry → Agents → Traces
  - Span hierarchy (parent → turns → model calls)
  - Latency breakdown
  - Token usage per call
  - Prompt and response content

### 🔹 Step 2 — Monitoring Dashboard (portal walkthrough)
Run `02_view_monitoring_guide.py` for a guided walkthrough, then show live in the portal:
- **Foundry portal** → Agent → **Monitor** tab
  - Token usage charts
  - Latency percentiles
  - Run success rate
  - Evaluation metrics (after Step 3)
- **Azure Monitor** → Application Insights → Transaction search

### 🔹 Step 3 — Continuous Evaluation (2-3 min)
Run `03_setup_continuous_evaluation.py`:
- Creates a continuous evaluation rule with **Violence detection**
- Generates agent traffic to trigger evaluations
- **Show in portal**: Agent → Monitor → Evaluation charts
- Explain: runs automatically on every response (max 50/hour)

### 🔹 Step 4 — Batch Evaluation (5-10 min)
Run `04_run_batch_evaluation.py`:
- Uploads test dataset (5 queries)
- Runs evaluation with 3 evaluators:
  - **Task Adherence** — Did the agent follow instructions?
  - **Coherence** — Are responses well-structured?
  - **Violence** — Safety check
- **Show in portal**: Foundry → Evaluations tab
  - Per-query scores and reasoning
  - Pass/fail counts per evaluator
  - Report URL for detailed analysis

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Your Application                          │
│  ┌──────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ Azure AI SDK  │  │ OpenTelemetry    │  │ Evaluation    │ │
│  │ (agents,      │  │ (traces, spans,  │  │ (continuous,  │ │
│  │  conversations│  │  content recording│ │  batch)       │ │
│  └──────┬───────┘  └────────┬─────────┘  └───────┬───────┘ │
└─────────┼──────────────────┼──────────────────────┼─────────┘
          │                  │                      │
          ▼                  ▼                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Azure AI Foundry (Microsoft Foundry)            │
│  ┌──────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ Agents       │  │ Traces View      │  │ Evaluations   │ │
│  │ Service      │  │ (90-day history) │  │ Tab           │ │
│  └──────────────┘  └────────┬─────────┘  └───────────────┘ │
│                             │                               │
│  ┌──────────────────────────▼───────────────────────────┐   │
│  │              Monitor Dashboard                        │   │
│  │  • Token usage  • Latency  • Success rate            │   │
│  │  • Evaluation scores  • Red team results             │   │
│  └──────────────────────────┬───────────────────────────┘   │
└─────────────────────────────┼───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                Azure Monitor (Application Insights)          │
│  • OpenTelemetry ingestion  • KQL queries  • Alerts         │
│  • Data retention (configurable)  • Workbooks               │
└─────────────────────────────────────────────────────────────┘
```

---

## Security & Privacy

> ⚠️ **Content recording is enabled** in this demo for educational purposes.

- This demo uses **synthetic data only** — no real user data
- Content recording captures prompts, responses, and tool arguments in traces
- **Disable content recording in production** unless compliance allows it
- Treat trace data as production telemetry with appropriate access controls
- Never store secrets, credentials, or tokens in prompts or tool arguments
- Data retention follows your Application Insights configuration

---

## Troubleshooting

| Issue | Resolution |
|-------|------------|
| No traces in Foundry | Verify App Insights connection. Wait 2-5 min. Check `00_validate_environment.py`. |
| Auth errors | Run `az login`. Check RBAC roles on App Insights and Foundry project. |
| Continuous eval not running | Verify project managed identity has "Azure AI User" role. |
| Evaluation fails | Check model deployment exists and has available quota. |
| Import errors | Run `pip install -r requirements.txt` in your virtual environment. |

---

## Additional Capabilities (Not in This Demo)

These features are available in Foundry Observability but not covered in this demo:

- **Scheduled Evaluations** (Preview) — Run evals on a schedule
- **Red Team Scans** (Preview) — Adversarial testing for security
- **Alerts** (Preview) — Anomaly detection for metrics
- **Framework Integrations** — LangChain, LangGraph, OpenAI Agents SDK tracing
- **Custom Evaluators** — Bring your own evaluation logic
- **Cluster Analysis** — Find patterns and errors in agent behavior
- **Prompt Optimizer** — Improve prompt quality based on evaluation data

---

## References

- [Set up tracing in Microsoft Foundry](https://learn.microsoft.com/azure/ai-studio/how-to/develop/trace-local-sdk)
- [Add client-side tracing to Foundry agents](https://learn.microsoft.com/azure/ai-studio/how-to/develop/trace-production-sdk)
- [Configure tracing for AI agent frameworks](https://learn.microsoft.com/azure/ai-studio/how-to/develop/trace-agent-framework)
- [Monitor agents with the Agent Monitoring Dashboard](https://learn.microsoft.com/azure/ai-studio/how-to/develop/monitor-agents-dashboard)
- [Evaluate your AI agents](https://learn.microsoft.com/azure/ai-studio/how-to/develop/evaluate-agent)
- [Azure SDK for Python - Telemetry samples](https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/ai/azure-ai-projects/samples/agents/telemetry)
