from __future__ import annotations

from typing import Any

from app.database import connect, json_dumps, json_loads, utc_now


def update_trust_scores(outcome: dict[str, Any]) -> list[dict[str, Any]]:
    correct = set(outcome.get("agents_correct", []))
    incorrect = set(outcome.get("agents_incorrect", []))
    changes: list[dict[str, Any]] = []

    with connect() as conn:
        rows = conn.execute("SELECT * FROM agent_states").fetchall()
        for row in rows:
            agent = row["agent"]
            before = float(row["trust_score"])
            delta = 0.0
            reason = "unchanged"
            if agent in correct:
                delta = 0.08 if agent == "risk" else 0.06
                reason = "prediction_or_gate_confirmed"
            if agent in incorrect:
                delta = -0.04 if agent == "planner" else -0.03
                reason = "position_contributed_to_failed_outcome"

            after = max(0.1, min(1.0, round(before + delta, 3)))
            history = json_loads(row["correctness_history_json"], [])
            if delta != 0:
                history.append(
                    {
                        "incident_id": outcome["incident_id"],
                        "delta": round(delta, 3),
                        "reason": reason,
                        "trust_before": before,
                        "trust_after": after,
                    }
                )
            context_multiplier = 1.0
            if agent == "risk" and agent in correct:
                context_multiplier = 1.25
            elif agent == "reliability" and agent in correct:
                context_multiplier = 1.30

            conn.execute(
                """
                UPDATE agent_states
                SET trust_score = ?, context_multiplier = ?, correctness_history_json = ?,
                    last_prediction = ?, updated_at = ?
                WHERE agent = ?
                """,
                (
                    after,
                    context_multiplier,
                    json_dumps(history[-12:]),
                    reason,
                    utc_now(),
                    agent,
                ),
            )
            changes.append(
                {
                    "agent": agent,
                    "trust_before": before,
                    "trust_after": after,
                    "delta": round(after - before, 3),
                    "reason": reason,
                }
            )

    return changes

