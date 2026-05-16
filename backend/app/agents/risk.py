from __future__ import annotations

from typing import Any


def evaluate(incident: dict[str, Any], planner_output: dict[str, Any]) -> dict[str, Any]:
    service = incident.get("service", "")
    severity = incident.get("severity", "").lower()
    latency = incident.get("latency_ms") or 0
    proposed_action = planner_output.get("proposed_action")

    payment_dependency = "payment" in service
    rollback_risk = proposed_action == "rollback_now" and payment_dependency
    failure_probability = 0.78 if rollback_risk else 0.42
    if severity == "high" and latency > 800:
        failure_probability += 0.05
    failure_probability = min(failure_probability, 0.94)

    dissent = rollback_risk or failure_probability > 0.70
    risk_level = "critical" if failure_probability >= 0.80 else "high" if dissent else "moderate"
    vote = "diagnostics_first" if dissent else proposed_action

    return {
        "agent": "risk",
        "position": (
            "Dissent: block immediate rollback until billing and dependency safety are checked."
            if dissent
            else "No blocking dissent; proceed with constrained execution."
        ),
        "confidence": 0.86 if dissent else 0.70,
        "reasoning_summary": (
            "Payment rollback can cascade into billing reconciliation and duplicated charge paths."
            if rollback_risk
            else "Known failure modes do not indicate catastrophic automation risk."
        ),
        "risk_level": risk_level,
        "failure_probability": round(failure_probability, 2),
        "possible_failure_mode": (
            "Rollback may desynchronize payment-api from billing dependency."
            if payment_dependency
            else "Automation could mask the true dependency failure."
        ),
        "dissent": dissent,
        "veto_request": dissent and failure_probability > 0.70,
        "vote": vote,
    }

