from __future__ import annotations

from pathlib import Path
from typing import Any

from app.config import settings


def render_report(
    incident: dict[str, Any],
    agent_outputs: list[dict[str, Any]],
    governance_decision: dict[str, Any],
    tool_actions: list[dict[str, Any]] | None = None,
) -> tuple[str, str]:
    lines = [
        f"# Pentiq Incident Report: {incident['incident_id']}",
        "",
        "## Incident Summary",
        f"- Service: {incident.get('service')}",
        f"- Severity: {incident.get('severity')}",
        f"- Latency: {incident.get('latency_ms')}ms",
        f"- Deployment: {incident.get('deployment_id')}",
        f"- Symptom: {incident.get('symptom')}",
        "",
        "## Governance Decision",
        f"- Decision: {governance_decision.get('decision')}",
        f"- Execution allowed: {governance_decision.get('execution_allowed')}",
        f"- Executor instruction: {governance_decision.get('executor_instruction')}",
        "",
        "## Agent Positions",
    ]
    for output in agent_outputs:
        lines.append(f"- {output.get('agent', '').title()}: {output.get('position')}")
    lines.extend(["", "## Votes and Vetoes"])
    for action, weight in governance_decision.get("weighted_votes", {}).items():
        lines.append(f"- {action}: {weight}")
    vetoes = governance_decision.get("vetoes", [])
    if vetoes:
        for veto in vetoes:
            lines.append(f"- Veto by {veto['agent']}: {veto['reason']}")
    else:
        lines.append("- No vetoes issued.")

    lines.extend(["", "## Tool Actions"])
    for action in tool_actions or []:
        lines.append(
            f"- {action.get('tool')}::{action.get('action')} -> "
            f"{action.get('status')} ({action.get('external_reference')})"
        )
    if not tool_actions:
        lines.append("- Pending execution.")

    lines.extend(
        [
            "",
            "## Next Recommended Step",
            "- Run dependency diagnostics before allowing destructive rollback actions.",
        ]
    )
    markdown = "\n".join(lines) + "\n"

    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / f"{incident['incident_id']}.md"
    path.write_text(markdown, encoding="utf-8")
    return markdown, str(path)

