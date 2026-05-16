from __future__ import annotations

from collections import defaultdict
from typing import Any

from app.database import connect, json_loads


def _active_rules() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT rule_id, version, text, condition, effect, status, created_by, created_at
            FROM constitution_rules
            WHERE status = 'active'
            ORDER BY version, rule_id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def _agent_states() -> dict[str, dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM agent_states").fetchall()
    states: dict[str, dict[str, Any]] = {}
    for row in rows:
        item = dict(row)
        item["veto_power"] = bool(item["veto_power"])
        item["correctness_history"] = json_loads(item.pop("correctness_history_json"), [])
        states[item["agent"]] = item
    return states


def _context_multiplier(agent: str, incident: dict[str, Any]) -> float:
    severity = incident.get("severity", "").lower()
    latency = incident.get("latency_ms") or 0
    if agent == "risk" and severity == "high":
        return 1.25
    if agent == "reliability" and latency > 800:
        return 1.30
    if agent == "planner" and severity == "high":
        return 0.85
    return 1.0


def calculate_decision(
    incident: dict[str, Any],
    planner: dict[str, Any],
    risk: dict[str, Any],
    reliability: dict[str, Any],
) -> dict[str, Any]:
    states = _agent_states()
    active_rules = _active_rules()
    outputs = {
        "planner": planner,
        "risk": risk,
        "reliability": reliability,
    }

    weighted_votes: defaultdict[str, float] = defaultdict(float)
    authority: dict[str, dict[str, float]] = {}
    for agent, output in outputs.items():
        state = states[agent]
        context = _context_multiplier(agent, incident)
        effective = state["trust_score"] * state["authority_weight"] * context
        authority[agent] = {
            "trust_score": round(state["trust_score"], 3),
            "base_authority": round(state["authority_weight"], 3),
            "context_multiplier": round(context, 3),
            "effective_authority": round(effective, 4),
        }
        weighted_votes[output.get("vote", "monitor_and_investigate")] += effective

    triggered: list[dict[str, Any]] = []
    vetoes: list[dict[str, Any]] = []
    rollback_blocked = False
    safe_actions_only = False

    severity = incident.get("severity", "").lower()
    latency = incident.get("latency_ms") or 0
    risk_failure = risk.get("failure_probability", 0)
    reliability_stability = reliability.get("stability_score", 1)

    for rule in active_rules:
        effect = rule["effect"]
        matched = False
        if effect == "require_risk_evaluation" and severity == "high":
            matched = True
        elif effect == "require_reliability_approval" and latency > 800:
            matched = True
        elif effect == "block_rollback" and risk_failure > 0.70:
            matched = True
            rollback_blocked = True
        elif effect == "safe_actions_only" and reliability_stability < 0.60:
            matched = True
            safe_actions_only = True
        if matched:
            triggered.append(rule)

    if risk.get("veto_request") and states["risk"]["veto_power"]:
        vetoes.append(
            {
                "agent": "risk",
                "reason": risk.get("possible_failure_mode"),
                "blocks": "rollback_now",
            }
        )
        rollback_blocked = True
    if reliability.get("veto_request") and states["reliability"]["veto_power"]:
        vetoes.append(
            {
                "agent": "reliability",
                "reason": reliability.get("dependency_warning"),
                "blocks": "destructive_actions",
            }
        )
        safe_actions_only = True

    total = sum(weighted_votes.values()) or 1.0
    normalized_votes = {
        action: round(weight / total, 3)
        for action, weight in sorted(weighted_votes.items(), key=lambda item: item[1], reverse=True)
    }
    planner_action = planner.get("proposed_action")
    winning_action = max(weighted_votes.items(), key=lambda item: item[1])[0]

    decision = winning_action
    if planner_action == "rollback_now" and (rollback_blocked or safe_actions_only):
        decision = "diagnostics_first"
    elif decision == "rollback_now" and safe_actions_only:
        decision = "diagnostics_first"

    execution_allowed = decision in {"diagnostics_first", "monitor_and_investigate"}
    if decision == "rollback_now" and not rollback_blocked and not safe_actions_only:
        execution_allowed = True

    executor_instruction = {
        "diagnostics_first": "Create issue, send alert, generate diagnostics report. Rollback remains blocked.",
        "monitor_and_investigate": "Create tracking issue and monitor without destructive changes.",
        "rollback_now": "Proceed with rollback side effects and audit trail.",
    }.get(decision, "Hold execution.")

    return {
        "incident_id": incident["incident_id"],
        "decision": decision,
        "execution_allowed": execution_allowed,
        "planner_proposed": planner_action,
        "executor_changed_action": planner_action != decision,
        "vetoes": vetoes,
        "weighted_votes": normalized_votes,
        "authority": authority,
        "rules_triggered": triggered,
        "rollback_blocked": rollback_blocked,
        "safe_actions_only": safe_actions_only,
        "executor_instruction": executor_instruction,
    }

