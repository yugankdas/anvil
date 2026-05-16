from __future__ import annotations

from typing import Any


def evaluate(
    incident: dict[str, Any],
    governance_decision: dict[str, Any],
    agent_outputs: list[dict[str, Any]],
) -> dict[str, Any]:
    veto_count = len(governance_decision.get("vetoes", []))
    changed = governance_decision.get("executor_changed_action", False)
    decision = governance_decision.get("decision")

    if changed:
        position = f"Governance changed execution path to {decision} after agent dissent."
    elif veto_count:
        position = f"Governance preserved {decision} with {veto_count} veto constraint(s)."
    else:
        position = f"Governance approved {decision}."

    rules = governance_decision.get("rules_triggered", [])
    return {
        "agent": "governance",
        "position": position,
        "confidence": 0.88,
        "reasoning_summary": (
            "Weighted authority, active constitutional rules, and veto requests were evaluated "
            "before executor authority was granted."
        ),
        "provisional_decision": decision,
        "next_step": governance_decision.get("executor_instruction"),
        "rules_triggered": rules,
        "agent_count_evaluated": len(agent_outputs),
    }

