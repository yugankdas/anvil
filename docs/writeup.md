# Pentiq Writeup

## Page 1 - Problem and Product

Incident automation is powerful, but production operations contain actions that can make failures worse: rollback, dependency mutation, alert escalation, and customer-facing remediation. Most agentic systems ask what to do next. Pentiq asks who should be trusted to decide, under what rules, and how those rules should evolve after outcomes are known.

Pentiq is an autonomous incident governance platform. It receives operational events through webhooks, routes them through five specialized agents, produces a governed decision, executes approved actions, and learns from the result.

The demo incident is a high-severity payment API latency spike after deployment. This is intentionally risky: the fastest action is rollback, but rollback may destabilize billing dependencies. The value of Pentiq is that disagreement changes the execution path.

Target users are platform teams, SRE teams, incident commanders, and organizations experimenting with autonomous remediation but concerned about auditability and control.

## Page 2 - Architecture and Agents

Pentiq has five institutional agents:

- Planner proposes fast operational paths.
- Risk predicts failure modes and issues dissent.
- Reliability evaluates stability and dependency health.
- Governance applies authority, voting, vetoes, and constitutional rules.
- Executor performs only approved side effects.

The governance engine calculates effective authority using trust score, authority weight, and context multiplier. High-severity incidents increase Risk authority. High-latency incidents increase Reliability authority. Veto-capable agents can block unsafe execution.

External tool actions include GitHub issue creation, Discord or Slack webhook alerts, and markdown incident report generation. Each tool action is stored with status, external reference, and trace metadata.

The backend uses FastAPI and SQLite for hackathon speed. The frontend uses Next.js with a dark neo-brutalist dashboard, React Flow graph, agent cards, veto badges, authority bars, constitution history, memory, and trace panels.

## Page 3 - Autonomy and Observability

Pentiq is autonomous because it can receive an incident, deliberate, decide, execute approved work, evaluate outcomes, and change future governance behavior without continuous human steering.

Institutional memory stores past incidents, decisions, outcomes, and lessons. After an outcome is submitted, trust scores update. If Risk and Reliability were correct, their authority increases. If Planner pushed a failed path, its trust decreases. Governance can then activate a constitutional amendment.

Observability is central. Every meaningful step is recorded as a trace event: webhook, agent output, vote, veto, governance decision, tool call, report generation, outcome evaluation, trust update, and constitution mutation. With `OMIUM_API_KEY` configured, those local trace events are also forwarded as sanitized Omium event spans under stable incident execution IDs such as `pentiq-INC-142`.

The current limitation is that governance-critical agent fields remain deterministic for reliability and speed. A production version would add deeper LLM-backed deliberation behind strict schemas, durable background workers, human approval gates, Omium dashboard deep links, and signed amendment audit trails.
