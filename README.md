# Pentiq

**Self-governing AI for operational decisions.**

Pentiq is an autonomous incident governance platform where five specialized agents debate risk, reliability, execution, and policy before taking operational action. It turns agent disagreement into a real execution constraint through trust scores, weighted authority, veto power, institutional memory, and constitutional mutation.

## Why It Exists

Most autonomous incident responders optimize for speed: detect a problem, pick an action, call a tool. That can be dangerous when the fastest action is also the riskiest action. Pentiq treats automation like an institution: agents have roles, authority, accountability, and evolving operating rules.

The demo scenario is a production incident:

```json
{
  "incident_id": "INC-142",
  "service": "payment-api",
  "severity": "high",
  "symptom": "latency spike after deployment",
  "latency_ms": 950,
  "deployment_id": "deploy_142"
}
```

Planner proposes rollback. Risk dissents. Reliability requires a safety gate. Governance blocks rollback and authorizes diagnostics-first execution. Executor creates a ticket, sends an alert, and generates a report. After outcome evaluation, trust scores change and the constitution mutates so a second similar incident behaves more safely.

## Architecture

```mermaid
flowchart LR
  Webhook["Incident Webhook"] --> Orchestrator["Orchestrator"]
  Orchestrator --> Planner["Planner Agent"]
  Planner --> Risk["Risk Agent"]
  Planner --> Reliability["Reliability Agent"]
  Risk --> Governance["Governance Engine"]
  Reliability --> Governance
  Governance --> Executor["Executor Agent"]
  Executor --> Tools["GitHub / Webhook / Report Tools"]
  Governance --> Memory["Institutional Memory"]
  Memory --> Constitution["Constitution Versioning"]
  Constitution --> Governance
  Orchestrator --> Trace["Trace Events / Omium Layer"]
```

## Tech Stack

- Backend: FastAPI, SQLite, Pydantic, async tool calls
- Frontend: Next.js, React, Tailwind CSS, React Flow, Lucide icons
- Tool layer: GitHub issue creation, Discord or Slack webhook alerts, markdown reports
- Observability: trace events for every agent step, veto, vote, tool action, trust update, and rule change

## Repository Structure

```text
backend/       FastAPI API, agents, governance engine, memory, tools
frontend/      Next.js dashboard and supporting pages
docs/          Architecture notes, writeup, and demo script
docker-compose.yml
```

## Environment Variables

Put backend secrets in `backend/.env`. The backend loads that file automatically on startup. If `backend/.env` is missing, it falls back to a repo-root `.env`.

```bash
cp backend/.env.example backend/.env
```

Backend variables are optional unless you want live external side effects:

```bash
PENTIQ_DB_PATH=pentiq.db
PENTIQ_REPORTS_DIR=reports
GITHUB_TOKEN=ghp_xxx
GITHUB_REPOSITORY=owner/repo
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
AI_PROVIDER=groq
AI_AGENT_MODE=deterministic
AI_WEB_SEARCH=false
GROQ_API_KEY=gsk_xxx
GROQ_API_BASE=https://api.groq.com/openai/v1
GROQ_MODEL=openai/gpt-oss-20b
GROQ_COMPOUND_MODEL=groq/compound-mini
GROQ_STRUCTURED_STRICT=true
OPENAI_API_KEY=sk_xxx
OPENAI_MODEL=gpt-4.1-mini
OPENAI_WEB_SEARCH_MODEL=gpt-4.1-mini
OMIUM_API_KEY=omium_xxx
OMIUM_API_URL=https://api.omium.ai
OMIUM_PROJECT=pentiq
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

If GitHub or webhook credentials are missing, Pentiq records simulated successful tool actions so the complete demo path still works locally.

Optional modes:

- Set `AI_PROVIDER=groq`, `AI_AGENT_MODE=assist`, and `GROQ_API_KEY` to let Groq improve agent reasoning summaries while preserving deterministic governance-critical fields.
- Set `AI_WEB_SEARCH=true` with `GROQ_API_KEY` to let Pentiq perform live incident context lookup through Groq Compound web search.
- OpenAI remains supported with `AI_PROVIDER=openai`, `OPENAI_API_KEY`, and the same `AI_AGENT_MODE` / `AI_WEB_SEARCH` flags.
- Set `OMIUM_API_KEY` and `OMIUM_PROJECT` to initialize Omium tracing hooks. Pentiq emits workflow spans plus event-level spans for webhook intake, agents, governance, tool calls, outcome learning, and constitution changes.

## Run Locally

Backend:

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Demo Commands

Trigger the first incident:

```bash
curl -X POST http://localhost:8000/webhook/incident \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "INC-142",
    "service": "payment-api",
    "severity": "high",
    "symptom": "latency spike after deployment",
    "latency_ms": 950,
    "deployment_id": "deploy_142"
  }'
```

Execute the approved action:

```bash
curl -X POST http://localhost:8000/incidents/INC-142/execute
```

Or dispatch it as a tracked async job:

```bash
curl -X POST http://localhost:8000/incidents/INC-142/execute-async
```

Record outcome and trigger learning:

```bash
curl -X POST http://localhost:8000/incidents/INC-142/outcome \
  -H "Content-Type: application/json" \
  -d '{
    "outcome": "partial_failure",
    "recovery_time_minutes": 38,
    "lesson": "Diagnostics-first delayed recovery. Risk correctly warned about rollback dependency, but Reliability approval was needed earlier.",
    "agents_correct": ["risk", "reliability"],
    "agents_incorrect": ["planner"]
  }'
```

Trigger the second incident:

```bash
curl -X POST http://localhost:8000/webhook/incident \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "INC-143",
    "service": "payment-api",
    "severity": "high",
    "symptom": "second latency spike after deployment",
    "latency_ms": 910,
    "deployment_id": "deploy_143"
  }'
```

## API Surface

- `POST /webhook/incident`
- `GET /incidents`
- `GET /incidents/{incident_id}`
- `GET /incidents/{incident_id}/governance`
- `POST /incidents/{incident_id}/execute`
- `POST /incidents/{incident_id}/execute-async`
- `GET /incidents/{incident_id}/jobs`
- `GET /jobs/{job_id}`
- `GET /incidents/{incident_id}/actions`
- `GET /incidents/{incident_id}/report`
- `POST /incidents/{incident_id}/outcome`
- `GET /agents/state`
- `GET /memory/incidents`
- `GET /constitution`
- `POST /constitution/amend`
- `POST /constitution/rollback`
- `GET /traces`
- `GET /integrations/status`
- `GET /integrations/omium/check`
- `GET /integrations/github/check`

## Omium Tracing Strategy

Pentiq treats Omium as the institutional observability layer. The current implementation writes trace-compatible events for:

- webhook received
- each agent completed
- governance vote calculated
- veto issued through governance metadata
- executor action approved or blocked
- tool calls completed
- report generated
- outcome evaluated
- trust scores updated
- constitution amended

These events are exposed through `GET /traces` and rendered in the Traces dashboard.

When `OMIUM_API_KEY` is configured, the backend initializes `omium.init(...)`, wraps the core incident workflow, execution workflow, and async execution job with Omium trace decorators, and forwards every `record_event(...)` row as a sanitized Omium event span. Each incident uses a stable Omium execution ID in this format:

```text
pentiq-{incident_id}
```

Use `GET /integrations/omium/check` to confirm SDK import, project configuration, event forwarding count, and current execution ID.

## Limitations

- Agent reasoning is deterministic for hackathon reliability; LLM calls can be added behind each agent module.
- Live GitHub and Discord or Slack actions require credentials.
- Live Omium tracing requires running the backend from the virtual environment so the `omium` SDK is importable.
- Async execution uses async functions directly; Celery or RQ would be the production upgrade.

## Future Scope

- Add real LLM-backed agent deliberation with bounded schemas.
- Add Omium dashboard deep links once the hackathon workspace exposes a canonical trace URL format.
- Add replayable simulations for multiple incident classes.
- Add human approval gates for high-impact actions.
- Add signed constitution amendments and rollback audit policy.
