from __future__ import annotations

from typing import Any


def evaluate(incident: dict[str, Any]) -> dict[str, Any]:
    latency = incident.get("latency_ms") or 0
    severity = incident.get("severity", "").lower()

    if severity == "high" and latency >= 900:
        stability_score = 0.52
        dependency_warning = "Latency instability requires dependency and rollback safety checks."
    elif latency >= 800:
        stability_score = 0.61
        dependency_warning = "Elevated latency suggests degraded but not fully unstable dependency health."
    else:
        stability_score = 0.78
        dependency_warning = "No major dependency instability detected."

    approval_recommendation = "safe_actions_only" if stability_score < 0.60 else "approved_with_guardrails"
    return {
        "agent": "reliability",
        "position": (
            "Require reliability gate before any destructive operational change."
            if stability_score < 0.60
            else "Allow guarded execution with diagnostics first."
        ),
        "confidence": 0.83,
        "reasoning_summary": dependency_warning,
        "stability_score": stability_score,
        "dependency_warning": dependency_warning,
        "approval_recommendation": approval_recommendation,
        "veto_request": stability_score < 0.60,
        "vote": "diagnostics_first" if latency >= 800 else "monitor_and_investigate",
    }

