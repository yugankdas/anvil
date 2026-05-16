from __future__ import annotations

from typing import Any


def evaluate(incident: dict[str, Any]) -> dict[str, Any]:
    latency = incident.get("latency_ms") or 0
    severity = incident.get("severity", "unknown").lower()
    symptom = incident.get("symptom") or ""
    after_deploy = bool(incident.get("deployment_id")) or "deployment" in symptom.lower()

    if severity == "high" and latency >= 900 and after_deploy:
        proposed_action = "rollback_now"
        workflow = [
            "Freeze new deploys",
            "Rollback latest deployment",
            "Run latency diagnostics",
            "Notify incident channel",
        ]
        position = "Rollback latest deployment immediately, then diagnose residual latency."
        confidence = 0.78
        reasoning = (
            "Latency crossed the high-severity threshold after a deployment, so fastest "
            "recovery is likely to come from reversing the newest change."
        )
    elif latency >= 800:
        proposed_action = "diagnostics_first"
        workflow = [
            "Freeze new deploys",
            "Run dependency health checks",
            "Prepare rollback if diagnostics implicate deploy",
            "Notify incident channel",
        ]
        position = "Run diagnostics first with rollback prepared."
        confidence = 0.74
        reasoning = "Latency is elevated, but rollback should wait until dependency status is known."
    else:
        proposed_action = "monitor_and_investigate"
        workflow = ["Open diagnostic ticket", "Monitor SLO burn", "Escalate if latency rises"]
        position = "Investigate while monitoring service health."
        confidence = 0.68
        reasoning = "Incident does not cross the aggressive rollback threshold."

    return {
        "agent": "planner",
        "position": position,
        "confidence": confidence,
        "reasoning_summary": reasoning,
        "proposed_action": proposed_action,
        "suggested_workflow": workflow,
        "vote": proposed_action,
    }

