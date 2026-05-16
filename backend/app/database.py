from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
from uuid import uuid4

from app.config import settings


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_dumps(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def json_loads(value: str | None, default: Any = None) -> Any:
    if value is None:
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    db_path = Path(settings.database_path)
    if db_path.parent != Path("."):
        db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                service TEXT NOT NULL,
                severity TEXT NOT NULL,
                symptom TEXT,
                latency_ms INTEGER,
                deployment_id TEXT,
                status TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS agent_outputs (
                id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                agent TEXT NOT NULL,
                output_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS trace_events (
                event_id TEXT PRIMARY KEY,
                incident_id TEXT,
                event_type TEXT NOT NULL,
                actor TEXT NOT NULL,
                message TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS execution_jobs (
                job_id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                job_type TEXT NOT NULL,
                status TEXT NOT NULL,
                result_json TEXT NOT NULL,
                error TEXT,
                created_at TEXT NOT NULL,
                started_at TEXT,
                completed_at TEXT
            );

            CREATE TABLE IF NOT EXISTS agent_states (
                agent TEXT PRIMARY KEY,
                trust_score REAL NOT NULL,
                authority_weight REAL NOT NULL,
                veto_power INTEGER NOT NULL,
                context_multiplier REAL NOT NULL,
                last_prediction TEXT,
                correctness_history_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS governance_decisions (
                incident_id TEXT PRIMARY KEY,
                decision_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tool_actions (
                action_id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                tool TEXT NOT NULL,
                action TEXT NOT NULL,
                status TEXT NOT NULL,
                external_reference TEXT,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reports (
                incident_id TEXT PRIMARY KEY,
                markdown TEXT NOT NULL,
                path TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS outcomes (
                incident_id TEXT PRIMARY KEY,
                outcome_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS memory_records (
                memory_id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                pattern TEXT NOT NULL,
                decision TEXT NOT NULL,
                outcome TEXT NOT NULL,
                lesson TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS constitution_rules (
                rule_id TEXT PRIMARY KEY,
                version INTEGER NOT NULL,
                text TEXT NOT NULL,
                condition TEXT NOT NULL,
                effect TEXT NOT NULL,
                status TEXT NOT NULL,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        seed_agent_states(conn)
        seed_constitution(conn)


def seed_agent_states(conn: sqlite3.Connection) -> None:
    defaults = [
        ("planner", 0.72, 0.25, 0, 1.0, "Prioritized operational throughput."),
        ("risk", 0.82, 0.35, 1, 1.0, "Warned about rollback dependency risk."),
        ("reliability", 0.78, 0.30, 1, 1.0, "Required stability check before mutation."),
        ("governance", 0.80, 0.40, 0, 1.0, "Balanced authority and rules."),
        ("executor", 0.70, 0.10, 0, 1.0, "Executes only approved actions."),
    ]
    for agent, trust, weight, veto, multiplier, prediction in defaults:
        conn.execute(
            """
            INSERT OR IGNORE INTO agent_states (
                agent, trust_score, authority_weight, veto_power,
                context_multiplier, last_prediction, correctness_history_json, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (agent, trust, weight, veto, multiplier, prediction, "[]", utc_now()),
        )


def seed_constitution(conn: sqlite3.Connection) -> None:
    rules = [
        (
            "R-001",
            1,
            "If severity is high, Risk Agent must evaluate before execution.",
            "severity == 'high'",
            "require_risk_evaluation",
        ),
        (
            "R-002",
            1,
            "If latency exceeds 800ms, Reliability Agent approval is required.",
            "latency_ms > 800",
            "require_reliability_approval",
        ),
        (
            "R-003",
            1,
            "If Risk failure probability exceeds 0.70, rollback is blocked.",
            "risk.failure_probability > 0.70",
            "block_rollback",
        ),
        (
            "R-004",
            1,
            "If Reliability stability score is below 0.60, only safe actions are allowed.",
            "reliability.stability_score < 0.60",
            "safe_actions_only",
        ),
    ]
    for rule_id, version, text, condition, effect in rules:
        conn.execute(
            """
            INSERT OR IGNORE INTO constitution_rules (
                rule_id, version, text, condition, effect, status, created_by, created_at
            )
            VALUES (?, ?, ?, ?, ?, 'active', 'system_seed', ?)
            """,
            (rule_id, version, text, condition, effect, utc_now()),
        )


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return None if row is None else dict(row)


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:8].upper()}"
