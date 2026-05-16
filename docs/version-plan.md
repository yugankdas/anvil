# Pentiq 5-Version Development Plan

## Version 1 - Core Agent Runtime

Goal: receive an incident, run all five agents, persist the lifecycle, and show the result in the dashboard.

Implemented:

- `POST /webhook/incident`
- five deterministic agent modules
- orchestrator service
- SQLite lifecycle storage
- trace event logging
- incident list and detail APIs
- dashboard agent cards and timeline

## Version 2 - Governance Layer

Goal: make disagreement affect execution.

Implemented:

- trust scores
- authority weights
- context multipliers
- Risk and Reliability veto power
- constitutional rule evaluation
- weighted governance votes
- executor action rewriting when rollback is vetoed

## Version 3 - Autonomous Execution and Tool Use

Goal: perform governed external side effects.

Implemented:

- `POST /incidents/{incident_id}/execute`
- GitHub issue tool with live or simulated mode
- Discord or Slack webhook alert tool with live or simulated mode
- markdown report generation
- tool action persistence
- execution trace events

## Version 4 - Institutional Memory and Constitutional Mutation

Goal: learn from outcomes and change future behavior.

Implemented:

- `POST /incidents/{incident_id}/outcome`
- memory records
- trust score updates
- constitution amendments
- constitution versioning
- second-run demo path with changed authority context

## Version 5 - Demo Polish and Observability

Goal: make the system judge-ready.

Implemented:

- dark neo-brutalist dashboard
- React Flow governance graph
- authority and veto visualization
- trace feed
- constitution panel
- memory panel
- README, architecture notes, writeup, demo script, and Docker setup

