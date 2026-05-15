# Graph Report - .  (2026-05-15)

## Corpus Check
- Corpus is ~4,973 words - fits in a single context window. You may not need a graph.

## Summary
- 152 nodes · 172 edges · 30 communities (23 shown, 7 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Agent Runtime Core|Agent Runtime Core]]
- [[_COMMUNITY_UI Component Library|UI Component Library]]
- [[_COMMUNITY_Agent Dashboard State|Agent Dashboard State]]
- [[_COMMUNITY_Governance UI Components|Governance UI Components]]
- [[_COMMUNITY_Backend Data Models|Backend Data Models]]
- [[_COMMUNITY_Governance Flow Graph|Governance Flow Graph]]
- [[_COMMUNITY_WebSocket Manager|WebSocket Manager]]
- [[_COMMUNITY_Dashboard Layout|Dashboard Layout]]
- [[_COMMUNITY_App Shell & Typography|App Shell & Typography]]
- [[_COMMUNITY_Design System Rationale|Design System Rationale]]
- [[_COMMUNITY_Next.js Configuration|Next.js Configuration]]
- [[_COMMUNITY_PostCSS Configuration|PostCSS Configuration]]
- [[_COMMUNITY_Agent Pipeline Pattern|Agent Pipeline Pattern]]
- [[_COMMUNITY_Base Agent Rationale|Base Agent Rationale]]
- [[_COMMUNITY_Project README|Project README]]
- [[_COMMUNITY_Realtime Broadcast Pattern|Realtime Broadcast Pattern]]

## God Nodes (most connected - your core abstractions)
1. `cn()` - 8 edges
2. `BaseAgent` - 7 edges
3. `ConnectionManager` - 5 edges
4. `ExecutorAgent` - 4 edges
5. `GovernanceAgent` - 4 edges
6. `PlannerAgent` - 4 edges
7. `ReliabilityAgent` - 4 edges
8. `RiskAgent` - 4 edges
9. `AgentOutput` - 4 edges
10. `TraceEvent` - 4 edges

## Surprising Connections (you probably didn't know these)
- `Neo-Brutalist Design System` --conceptually_related_to--> `Governance Decision Theater UI Pattern`  [INFERRED]
  frontend/src/app/globals.css → frontend/src/components/governance/GovernancePanel.tsx
- `Neo-Brutalist Design System` --conceptually_related_to--> `Institutional State Panel`  [INFERRED]
  frontend/src/app/globals.css → frontend/src/components/agents/AgentCard.tsx
- `Governance Decision Theater UI Pattern` --semantically_similar_to--> `Institutional State Panel`  [INFERRED] [semantically similar]
  frontend/src/components/governance/GovernancePanel.tsx → frontend/src/components/agents/AgentCard.tsx
- `ExecutorAgent` --uses--> `BaseAgent`  [INFERRED]
  backend/agents/executor.py → backend/agents/base.py
- `GovernanceAgent` --uses--> `BaseAgent`  [INFERRED]
  backend/agents/governance.py → backend/agents/base.py

## Hyperedges (group relationships)
- **Governance Agent Pipeline** — planner_planneragent, risk_riskagent, reliability_reliabilityagent, governance_governanceagent, executor_executoragent [EXTRACTED 1.00]
- **Dashboard Panel Architecture** — agentcard_agentcard, governancepanel_governancepanel, tracepanel_tracepanel, timelinepanel_timelinepanel, governancegraph_governancegraph [EXTRACTED 1.00]
- **SQLAlchemy Data Models** — incident_incident, agent_output_agentoutput, trace_event_traceevent [EXTRACTED 1.00]

## Communities (30 total, 7 thin omitted)

### Community 0 - "Agent Runtime Core"
Cohesion: 0.09
Nodes (7): BaseAgent, ExecutorAgent, GovernanceAgent, PlannerAgent, ReliabilityAgent, RiskAgent, BaseAgent

### Community 1 - "UI Component Library"
Cohesion: 0.12
Nodes (15): cn(), TracePanel(), TracePanelProps, Badge(), BadgeProps, badgeVariants, Button, ButtonProps (+7 more)

### Community 2 - "Agent Dashboard State"
Cohesion: 0.15
Nodes (12): AgentCard(), AgentCardProps, [agents, setAgents], { connected, realtimeOutputs, realtimeEvents, activeAgents, incidentStatus }, displayAgents, useWebSocket(), IncidentSubmit(), getAgentsState() (+4 more)

### Community 3 - "Governance UI Components"
Cohesion: 0.18
Nodes (11): DecisionBlock(), DecisionBlockProps, GovernancePanel(), GovernancePanelProps, keyEvents, TimelinePanelProps, AgentOutput, AgentStatus (+3 more)

### Community 4 - "Backend Data Models"
Cohesion: 0.14
Nodes (7): Base, BaseModel, AgentOutput, Incident, TraceEvent, AgentState, IncidentPayload

### Community 5 - "Governance Flow Graph"
Cohesion: 0.22
Nodes (8): agentName, [edges, setEdges, onEdgesChange], GovernanceGraphProps, initialEdges, initialNodes, key, [nodes, setNodes, onNodesChange], onConnect

### Community 7 - "Dashboard Layout"
Cohesion: 0.5
Nodes (3): MainLayout(), MainLayoutProps, TopBar()

### Community 8 - "App Shell & Typography"
Cohesion: 0.6
Nodes (3): metadata, jetBrainsMono, spaceGrotesk

### Community 10 - "Design System Rationale"
Cohesion: 1.0
Nodes (3): Governance Decision Theater UI Pattern, Institutional State Panel, Neo-Brutalist Design System

## Knowledge Gaps
- **40 isolated node(s):** `Process the incident and return a structured output.         Returns dict with:`, `nextConfig`, `config`, `metadata`, `{ connected, realtimeOutputs, realtimeEvents, activeAgents, incidentStatus }` (+35 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `cn()` connect `UI Component Library` to `Agent Dashboard State`, `Governance UI Components`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `BaseAgent` (e.g. with `ExecutorAgent` and `GovernanceAgent`) actually correct?**
  _`BaseAgent` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Process the incident and return a structured output.         Returns dict with:`, `nextConfig`, `config` to the rest of the system?**
  _40 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Agent Runtime Core` be split into smaller, more focused modules?**
  _Cohesion score 0.09 - nodes in this community are weakly interconnected._
- **Should `UI Component Library` be split into smaller, more focused modules?**
  _Cohesion score 0.12 - nodes in this community are weakly interconnected._
- **Should `Backend Data Models` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._