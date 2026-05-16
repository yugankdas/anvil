# Pentiq Architecture

Pentiq is organized around institutional roles rather than one general-purpose assistant. Each agent produces structured JSON. Governance combines those outputs with trust scores, authority weights, context multipliers, veto privileges, and active constitutional rules.

## Runtime Flow

```mermaid
sequenceDiagram
  participant W as Webhook
  participant O as Orchestrator
  participant P as Planner
  participant R as Risk
  participant S as Reliability
  participant G as Governance
  participant E as Executor
  participant T as Tools
  participant M as Memory

  W->>O: Incident payload
  O->>P: Propose workflow
  O->>R: Evaluate failure modes
  O->>S: Check stability
  O->>G: Calculate weighted decision
  G-->>O: Decision, votes, vetoes
  O->>E: Approved action only
  E->>T: GitHub / alert / report
  O->>M: Outcome evaluation
  M->>G: Trust update and amendment
```

## Agents

| Agent | Role | Main Output |
| --- | --- | --- |
| Planner | Maximize operational speed | proposed action, workflow, vote |
| Risk | Minimize catastrophic execution | risk level, failure probability, dissent, veto request |
| Reliability | Preserve stability | stability score, dependency warning, approval recommendation |
| Governance | Decide under rules | final decision, vetoes, weighted votes, executor instruction |
| Executor | Perform approved work | pending action, execution plan, tool calls |

## Governance Formula

```text
effective_authority = trust_score * authority_weight * context_multiplier
```

High-severity incidents increase Risk authority. Latency above 800ms increases Reliability authority. Planner authority is reduced during high-risk conditions.

## Constitutional Rules

Seeded rules:

1. If severity is high, Risk Agent must evaluate before execution.
2. If latency exceeds 800ms, Reliability Agent approval is required.
3. If Risk failure probability exceeds 0.70, rollback is blocked.
4. If Reliability stability score is below 0.60, only safe actions are allowed.

After outcomes, Governance can activate a new rule. The first demo outcome creates the rule:

```text
High-severity latency incidents above 800ms require Reliability approval before rollback.
```

## Persistence

SQLite stores:

- incidents
- agent outputs
- governance decisions
- tool actions
- trace events
- reports
- outcomes
- memory records
- agent states
- constitution rules

