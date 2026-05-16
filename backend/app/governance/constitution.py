from __future__ import annotations

from typing import Any

from app.database import connect, new_id, utc_now


def list_constitution() -> dict[str, Any]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT rule_id, version, text, condition, effect, status, created_by, created_at
            FROM constitution_rules
            ORDER BY version DESC, rule_id
            """
        ).fetchall()
    rules = [dict(row) for row in rows]
    active_versions = [rule["version"] for rule in rules if rule["status"] == "active"]
    return {
        "current_version": max(active_versions) if active_versions else 1,
        "rules": rules,
    }


def propose_amendment(text: str, condition: str, effect: str, created_by: str) -> dict[str, Any]:
    with connect() as conn:
        current = conn.execute("SELECT COALESCE(MAX(version), 1) AS version FROM constitution_rules").fetchone()
        version = int(current["version"]) + 1
        rule_id = new_id("R")
        conn.execute(
            """
            INSERT INTO constitution_rules (
                rule_id, version, text, condition, effect, status, created_by, created_at
            )
            VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
            """,
            (rule_id, version, text, condition, effect, created_by, utc_now()),
        )
    return {
        "rule_id": rule_id,
        "version": version,
        "text": text,
        "condition": condition,
        "effect": effect,
        "status": "active",
        "created_by": created_by,
    }


def rollback_to_version(version: int) -> dict[str, Any]:
    with connect() as conn:
        conn.execute(
            """
            UPDATE constitution_rules
            SET status = CASE WHEN version <= ? THEN 'active' ELSE 'rolled_back' END
            """,
            (version,),
        )
    return list_constitution()


def propose_learning_amendment(incident: dict[str, Any], outcome: dict[str, Any]) -> dict[str, Any] | None:
    latency = incident.get("latency_ms") or 0
    severity = incident.get("severity", "").lower()
    correct = set(outcome.get("agents_correct", []))
    if severity == "high" and latency > 800 and {"risk", "reliability"} & correct:
        return propose_amendment(
            text="High-severity latency incidents above 800ms require Reliability approval before rollback.",
            condition="severity == 'high' AND latency_ms > 800",
            effect="require_reliability_approval",
            created_by="governance_agent",
        )
    return None

