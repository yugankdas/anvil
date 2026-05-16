from __future__ import annotations

from typing import Any

from app.database import connect, json_dumps, new_id, utc_now
from app.governance.constitution import propose_learning_amendment
from app.governance.trust import update_trust_scores
from app.services.tracing import record_event


def record_outcome(incident: dict[str, Any], outcome: dict[str, Any]) -> dict[str, Any]:
    outcome_with_id = {"incident_id": incident["incident_id"], **outcome}
    trust_changes = update_trust_scores(outcome_with_id)
    amendment = propose_learning_amendment(incident, outcome_with_id)

    pattern = "high latency after deployment" if incident.get("latency_ms", 0) > 800 else "operational incident"
    with connect() as conn:
        decision_row = conn.execute(
            "SELECT decision_json FROM governance_decisions WHERE incident_id = ?",
            (incident["incident_id"],),
        ).fetchone()
        decision = "unknown"
        if decision_row:
            import json

            decision = json.loads(decision_row["decision_json"]).get("decision", "unknown")
        conn.execute(
            """
            INSERT OR REPLACE INTO outcomes (incident_id, outcome_json, created_at)
            VALUES (?, ?, ?)
            """,
            (incident["incident_id"], json_dumps(outcome_with_id), utc_now()),
        )
        conn.execute(
            """
            INSERT INTO memory_records (
                memory_id, incident_id, pattern, decision, outcome, lesson, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_id("MEM"),
                incident["incident_id"],
                pattern,
                decision,
                outcome["outcome"],
                outcome["lesson"],
                utc_now(),
            ),
        )
        conn.execute(
            "UPDATE incidents SET status = ?, updated_at = ? WHERE incident_id = ?",
            ("learned", utc_now(), incident["incident_id"]),
        )

    record_event(
        "outcome_evaluated",
        "governance",
        "Outcome recorded; trust scores and constitutional rules evaluated.",
        incident["incident_id"],
        {"trust_changes": trust_changes, "amendment": amendment},
    )
    return {
        "outcome": outcome_with_id,
        "trust_changes": trust_changes,
        "amendment": amendment,
    }

