import sys, json
from graphify.build import build_from_json
from graphify.cluster import score_all
from graphify.analyze import god_nodes, surprising_connections, suggest_questions
from graphify.report import generate
from pathlib import Path

extraction = json.loads(Path('graphify-out/.graphify_extract.json').read_text(encoding='utf-8'))
detection  = json.loads(Path('graphify-out/.graphify_detect.json').read_text(encoding='utf-8'))
analysis   = json.loads(Path('graphify-out/.graphify_analysis.json').read_text(encoding='utf-8'))

G = build_from_json(extraction)
communities = {int(k): v for k, v in analysis['communities'].items()}
cohesion = {int(k): v for k, v in analysis['cohesion'].items()}
tokens = {'input': extraction.get('input_tokens', 0), 'output': extraction.get('output_tokens', 0)}

labels = {
    0: "Agent Runtime Core",
    1: "UI Component Library",
    2: "Agent Dashboard State",
    3: "Governance UI Components",
    4: "Backend Data Models",
    5: "Governance Flow Graph",
    6: "WebSocket Manager",
    7: "Dashboard Layout",
    8: "App Shell & Typography",
    9: "Incident Routes",
    10: "Design System Rationale",
    11: "FastAPI Application Entry",
    12: "Database Engine",
    13: "Orchestrator Runtime",
    14: "Next.js Configuration",
    15: "PostCSS Configuration",
    16: "Agent Pipeline Pattern",
    17: "Base Agent Rationale",
    18: "Agents Package Init",
    19: "App Package Init",
    20: "Database Package Init",
    21: "Models Package Init",
    22: "Orchestrator Package Init",
    23: "Routes Package Init",
    24: "Services Package Init",
    25: "WebSocket Package Init",
    26: "Next.js Type Declarations",
    27: "Tailwind Configuration",
    28: "Project README",
    29: "Realtime Broadcast Pattern",
}

questions = suggest_questions(G, communities, labels)

report = generate(G, communities, cohesion, labels, analysis['gods'], analysis['surprises'], detection, tokens, '.', suggested_questions=questions)
Path('graphify-out/GRAPH_REPORT.md').write_text(report, encoding='utf-8')
Path('graphify-out/.graphify_labels.json').write_text(json.dumps({str(k): v for k, v in labels.items()}), encoding='utf-8')
print('Report updated with community labels')
