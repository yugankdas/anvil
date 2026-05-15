import json
from pathlib import Path

# For this small corpus, the semantic extraction focuses on cross-file architectural 
# relationships that AST cannot detect (shared patterns, design intent, data flow)
semantic = {
    "nodes": [
        {"id": "readme", "label": "README", "file_type": "document", "source_file": "frontend/README.md", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None},
        {"id": "pentiq_governance_runtime", "label": "Pentiq Governance Runtime", "file_type": "rationale", "source_file": "backend/orchestrator/runtime.py", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None},
        {"id": "agent_pipeline_pattern", "label": "Sequential Agent Pipeline Pattern", "file_type": "rationale", "source_file": "backend/orchestrator/runtime.py", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None},
        {"id": "realtime_websocket_broadcast", "label": "Realtime WebSocket Broadcast Pattern", "file_type": "rationale", "source_file": "backend/websocket/manager.py", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None},
        {"id": "neo_brutalist_design_system", "label": "Neo-Brutalist Design System", "file_type": "rationale", "source_file": "frontend/src/app/globals.css", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None},
        {"id": "governance_decision_theater", "label": "Governance Decision Theater UI Pattern", "file_type": "rationale", "source_file": "frontend/src/components/governance/GovernancePanel.tsx", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None},
        {"id": "institutional_state_panel", "label": "Institutional State Panel", "file_type": "rationale", "source_file": "frontend/src/components/agents/AgentCard.tsx", "source_location": None, "source_url": None, "captured_at": None, "author": None, "contributor": None}
    ],
    "edges": [
        {"source": "runtime_process_incident", "target": "manager_connectionmanager", "relation": "shares_data_with", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "runtime_process_incident", "target": "planner_planneragent", "relation": "calls", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "runtime_process_incident", "target": "risk_riskagent", "relation": "calls", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "runtime_process_incident", "target": "reliability_reliabilityagent", "relation": "calls", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "runtime_process_incident", "target": "governance_governanceagent", "relation": "calls", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "runtime_process_incident", "target": "executor_executoragent", "relation": "calls", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "page_home", "target": "usewebsocket_usewebsocket", "relation": "calls", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "frontend/src/app/page.tsx", "source_location": None, "weight": 1.0},
        {"source": "agentcard_agentcard", "target": "statusbadge_statusbadge", "relation": "references", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "frontend/src/components/agents/AgentCard.tsx", "source_location": None, "weight": 1.0},
        {"source": "governancepanel_governancepanel", "target": "decisionblock_decisionblock", "relation": "references", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "frontend/src/components/governance/GovernancePanel.tsx", "source_location": None, "weight": 1.0},
        {"source": "pentiq_governance_runtime", "target": "agent_pipeline_pattern", "relation": "conceptually_related_to", "confidence": "INFERRED", "confidence_score": 0.95, "source_file": "backend/orchestrator/runtime.py", "source_location": None, "weight": 1.0},
        {"source": "realtime_websocket_broadcast", "target": "usewebsocket_usewebsocket", "relation": "conceptually_related_to", "confidence": "INFERRED", "confidence_score": 0.95, "source_file": "backend/websocket/manager.py", "source_location": None, "weight": 1.0},
        {"source": "neo_brutalist_design_system", "target": "governance_decision_theater", "relation": "conceptually_related_to", "confidence": "INFERRED", "confidence_score": 0.85, "source_file": "frontend/src/app/globals.css", "source_location": None, "weight": 1.0},
        {"source": "neo_brutalist_design_system", "target": "institutional_state_panel", "relation": "conceptually_related_to", "confidence": "INFERRED", "confidence_score": 0.85, "source_file": "frontend/src/app/globals.css", "source_location": None, "weight": 1.0},
        {"source": "governance_decision_theater", "target": "institutional_state_panel", "relation": "semantically_similar_to", "confidence": "INFERRED", "confidence_score": 0.75, "source_file": "frontend/src/components/governance/GovernancePanel.tsx", "source_location": None, "weight": 1.0},
        {"source": "risk_riskagent", "target": "governance_governanceagent", "relation": "shares_data_with", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/agents/governance.py", "source_location": None, "weight": 1.0},
        {"source": "reliability_reliabilityagent", "target": "governance_governanceagent", "relation": "shares_data_with", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/agents/governance.py", "source_location": None, "weight": 1.0},
        {"source": "planner_planneragent", "target": "risk_riskagent", "relation": "shares_data_with", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/agents/risk.py", "source_location": None, "weight": 1.0},
        {"source": "governance_governanceagent", "target": "executor_executoragent", "relation": "shares_data_with", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/agents/executor.py", "source_location": None, "weight": 1.0}
    ],
    "hyperedges": [
        {"id": "governance_agent_chain", "label": "Governance Agent Pipeline", "nodes": ["planner_planneragent", "risk_riskagent", "reliability_reliabilityagent", "governance_governanceagent", "executor_executoragent"], "relation": "participate_in", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/orchestrator/runtime.py"},
        {"id": "frontend_dashboard_panels", "label": "Dashboard Panel Architecture", "nodes": ["agentcard_agentcard", "governancepanel_governancepanel", "tracepanel_tracepanel", "timelinepanel_timelinepanel", "governancegraph_governancegraph"], "relation": "form", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "frontend/src/app/page.tsx"},
        {"id": "sqlalchemy_models", "label": "SQLAlchemy Data Models", "nodes": ["incident_incident", "agent_output_agentoutput", "trace_event_traceevent"], "relation": "participate_in", "confidence": "EXTRACTED", "confidence_score": 1.0, "source_file": "backend/models/incident.py"}
    ],
    "input_tokens": 0,
    "output_tokens": 0
}

Path('graphify-out/.graphify_chunk_01.json').write_text(json.dumps(semantic, indent=2))
Path('graphify-out/.graphify_semantic_new.json').write_text(json.dumps(semantic, indent=2))
Path('graphify-out/.graphify_semantic.json').write_text(json.dumps(semantic, indent=2))
print(f"Semantic: {len(semantic['nodes'])} nodes, {len(semantic['edges'])} edges, {len(semantic['hyperedges'])} hyperedges")
