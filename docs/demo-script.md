# Pentiq 5-Minute Demo Script

## 0:00-0:30 - Problem

Autonomous systems should not blindly execute operational actions. In incident response, unsafe automation can make failures worse. Pentiq solves this by governing autonomous decisions through specialized agents, authority, vetoes, memory, and evolving rules.

## 0:30-1:00 - Trigger

Trigger `INC-142`.

Show:

```text
payment-api latency: 950ms
severity: high
latest deployment: deploy_142
```

## 1:00-2:00 - Agent Governance

Show:

- Planner proposes immediate rollback.
- Risk dissents because rollback may affect billing dependencies.
- Reliability requires a safety gate due to instability.
- Governance calculates weighted votes and applies vetoes.

Key line:

```text
Agent disagreement changed execution.
```

## 2:00-3:00 - Execution

Show:

```text
Rollback blocked.
Diagnostics required first.
GitHub issue created.
Webhook alert sent.
Incident report generated.
```

## 3:00-4:00 - Learning

Record the outcome.

Show:

- Risk trust increases.
- Reliability trust increases.
- Planner trust decreases.
- Constitution version increments.
- A new rule becomes active.

## 4:00-5:00 - Improved Second Run

Trigger `INC-143`.

Show:

- Reliability approval is mandatory earlier.
- Risk dissent carries more weight.
- Governance behavior changes.
- Trace feed captures the causal chain.

Closing:

```text
Pentiq does not just automate incident response. It learns how to govern automation itself.
```

