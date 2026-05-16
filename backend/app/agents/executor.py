from __future__ import annotations

from typing import Any


def evaluate(incident: dict[str, Any], governance_decision: dict[str, Any]) -> dict[str, Any]:
    decision = governance_decision.get("decision")
    execution_allowed = governance_decision.get("execution_allowed", False)

    if not execution_allowed:
        position = "Execution blocked until governance requirements are satisfied."
        plan = ["Hold external side effects", "Request manual approval", "Continue monitoring"]
        required_approval = True
    elif decision == "diagnostics_first":
        position = "Action pending: create incident ticket, send alert, and generate diagnostics report."
        plan = ["Create GitHub incident issue", "Send operations alert", "Generate markdown report"]
        required_approval = False
    elif decision == "rollback_now":
        position = "Action pending: execute rollback path with external audit trail."
        plan = ["Create rollback issue", "Send rollback alert", "Generate rollback report"]
        required_approval = False
    else:
        position = "Action pending: monitor and document current incident state."
        plan = ["Create tracking issue", "Generate monitoring report"]
        required_approval = False

    return {
        "agent": "executor",
        "position": position,
        "confidence": 0.79,
        "reasoning_summary": "Executor receives only the governance-approved action surface.",
        "action_pending": execution_allowed,
        "execution_plan": plan,
        "required_approval": required_approval,
        "approved_action": decision,
    }

