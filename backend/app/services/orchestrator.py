from __future__ import annotations

from typing import Any

from app.agents import executor, governance, planner, reliability, risk
from app.database import connect, json_dumps, json_loads, new_id, utc_now
from app.governance.engine import calculate_decision
from app.services.jobs import list_jobs, update_job
from app.services.llm import enhance_agent_output, incident_web_context
from app.services.tracing import omium_execution_id, omium_trace, record_event, set_omium_execution
from app.tools.github_tool import create_issue
from app.tools.report_tool import render_report
from app.tools.webhook_tool import send_alert


def _incident_from_row(row: Any) -> dict[str, Any]:
    item = dict(row)
    payload = json_loads(item.pop("payload_json"), {})
    return {**payload, "status": item["status"], "created_at": item["created_at"], "updated_at": item["updated_at"]}


def store_agent_output(incident_id: str, output: dict[str, Any]) -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO agent_outputs (id, incident_id, agent, output_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (new_id("AO"), incident_id, output["agent"], json_dumps(output), utc_now()),
        )


def store_governance_decision(incident_id: str, decision: dict[str, Any]) -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO governance_decisions (incident_id, decision_json, created_at)
            VALUES (?, ?, ?)
            """,
            (incident_id, json_dumps(decision), utc_now()),
        )


def get_incident(incident_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM incidents WHERE incident_id = ?",
            (incident_id,),
        ).fetchone()
    return _incident_from_row(row) if row else None


def list_incidents() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM incidents ORDER BY created_at DESC").fetchall()
    return [_incident_from_row(row) for row in rows]


def get_agent_outputs(incident_id: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT agent, output_json, created_at
            FROM agent_outputs
            WHERE incident_id = ?
            ORDER BY created_at
            """,
            (incident_id,),
        ).fetchall()
    outputs = []
    for row in rows:
        output = json_loads(row["output_json"], {})
        output["created_at"] = row["created_at"]
        outputs.append(output)
    return outputs


def get_governance_decision(incident_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT decision_json, created_at FROM governance_decisions WHERE incident_id = ?",
            (incident_id,),
        ).fetchone()
    if not row:
        return None
    decision = json_loads(row["decision_json"], {})
    decision["created_at"] = row["created_at"]
    return decision


def get_trace_events(incident_id: str | None = None) -> list[dict[str, Any]]:
    with connect() as conn:
        if incident_id:
            rows = conn.execute(
                """
                SELECT * FROM trace_events
                WHERE incident_id = ?
                ORDER BY created_at
                """,
                (incident_id,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM trace_events ORDER BY created_at DESC LIMIT 100").fetchall()
    events = []
    for row in rows:
        item = dict(row)
        item["metadata"] = json_loads(item.pop("metadata_json"), {})
        item["omium_trace_id"] = item["metadata"].get("omium_trace_id")
        events.append(item)
    return events


def get_tool_actions(incident_id: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM tool_actions
            WHERE incident_id = ?
            ORDER BY created_at
            """,
            (incident_id,),
        ).fetchall()
    actions = []
    for row in rows:
        item = dict(row)
        item["result"] = json_loads(item.pop("result_json"), {})
        actions.append(item)
    return actions


def get_report(incident_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM reports WHERE incident_id = ?", (incident_id,)).fetchone()
    return dict(row) if row else None


def get_memory_records() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM memory_records ORDER BY created_at DESC").fetchall()
    return [dict(row) for row in rows]


def get_lifecycle(incident_id: str) -> dict[str, Any] | None:
    incident = get_incident(incident_id)
    if not incident:
        return None
    return {
        "incident": incident,
        "omium_trace_id": omium_execution_id(incident_id),
        "agent_outputs": get_agent_outputs(incident_id),
        "governance": get_governance_decision(incident_id),
        "tool_actions": get_tool_actions(incident_id),
        "report": get_report(incident_id),
        "trace_events": get_trace_events(incident_id),
        "jobs": list_jobs(incident_id),
    }


async def _enhance_or_keep(
    incident_id: str,
    agent: str,
    incident: dict[str, Any],
    output: dict[str, Any],
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        enhanced = await enhance_agent_output(agent, incident, output, context)
        if enhanced.get("llm_enhanced"):
            record_event(
                "llm_agent_enhanced",
                agent,
                f"{agent.title()} Agent output enhanced by the configured LLM provider.",
                incident_id,
                {"model": enhanced.get("llm_model"), "llm_notes": enhanced.get("llm_notes", [])},
            )
        return enhanced
    except Exception as exc:
        record_event(
            "llm_agent_enhancement_failed",
            agent,
            f"{agent.title()} Agent retained deterministic output after LLM enhancement failed.",
            incident_id,
            {"error": str(exc)},
        )
        return output


@omium_trace("pentiq.process_incident", span_type="workflow", component="orchestrator")
async def process_incident(payload: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    incident_id = payload["incident_id"]
    set_omium_execution(incident_id)
    incident_payload = {
        "incident_id": incident_id,
        "service": payload["service"],
        "severity": payload["severity"],
        "symptom": payload.get("symptom"),
        "latency_ms": payload.get("latency_ms"),
        "deployment_id": payload.get("deployment_id"),
        "timestamp": payload.get("timestamp"),
    }

    with connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO incidents (
                incident_id, service, severity, symptom, latency_ms, deployment_id,
                status, payload_json, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, COALESCE(
                (SELECT created_at FROM incidents WHERE incident_id = ?), ?
            ), ?)
            """,
            (
                incident_id,
                incident_payload["service"],
                incident_payload["severity"],
                incident_payload.get("symptom"),
                incident_payload.get("latency_ms"),
                incident_payload.get("deployment_id"),
                "received",
                json_dumps(incident_payload),
                incident_id,
                now,
                now,
            ),
        )

    record_event(
        "webhook_received",
        "webhook",
        "Incident webhook received by Pentiq.",
        incident_id,
        incident_payload,
    )

    external_context: dict[str, Any] | None = None
    try:
        external_context = await incident_web_context(incident_payload)
        if external_context:
            record_event(
                "web_context_lookup",
                "ai_web_search",
                "Live web context lookup completed for incident.",
                incident_id,
                external_context,
            )
    except Exception as exc:
        record_event(
            "web_context_lookup_failed",
            "ai_web_search",
            "Live web context lookup failed; proceeding with deterministic incident context.",
            incident_id,
            {"error": str(exc)},
        )

    planner_output = planner.evaluate(incident_payload)
    planner_output = await _enhance_or_keep(
        incident_id,
        "planner",
        incident_payload,
        planner_output,
        external_context,
    )
    store_agent_output(incident_id, planner_output)
    record_event("agent_completed", "planner", planner_output["position"], incident_id, planner_output)

    risk_output = risk.evaluate(incident_payload, planner_output)
    risk_output = await _enhance_or_keep(
        incident_id,
        "risk",
        incident_payload,
        risk_output,
        {"planner": planner_output, "external_context": external_context},
    )
    store_agent_output(incident_id, risk_output)
    record_event("agent_completed", "risk", risk_output["position"], incident_id, risk_output)

    reliability_output = reliability.evaluate(incident_payload)
    reliability_output = await _enhance_or_keep(
        incident_id,
        "reliability",
        incident_payload,
        reliability_output,
        {"planner": planner_output, "risk": risk_output, "external_context": external_context},
    )
    store_agent_output(incident_id, reliability_output)
    record_event(
        "agent_completed",
        "reliability",
        reliability_output["position"],
        incident_id,
        reliability_output,
    )

    decision = calculate_decision(incident_payload, planner_output, risk_output, reliability_output)
    store_governance_decision(incident_id, decision)
    record_event(
        "governance_decision",
        "governance",
        f"Governance selected {decision['decision']}.",
        incident_id,
        decision,
    )

    governance_output = governance.evaluate(
        incident_payload,
        decision,
        [planner_output, risk_output, reliability_output],
    )
    governance_output = await _enhance_or_keep(
        incident_id,
        "governance",
        incident_payload,
        governance_output,
        {"governance_decision": decision, "external_context": external_context},
    )
    store_agent_output(incident_id, governance_output)
    record_event("agent_completed", "governance", governance_output["position"], incident_id, governance_output)

    executor_output = executor.evaluate(incident_payload, decision)
    executor_output = await _enhance_or_keep(
        incident_id,
        "executor",
        incident_payload,
        executor_output,
        {"governance_decision": decision, "external_context": external_context},
    )
    store_agent_output(incident_id, executor_output)
    record_event("agent_completed", "executor", executor_output["position"], incident_id, executor_output)

    status = "awaiting_execution" if decision["execution_allowed"] else "blocked"
    with connect() as conn:
        conn.execute(
            "UPDATE incidents SET status = ?, updated_at = ? WHERE incident_id = ?",
            (status, utc_now(), incident_id),
        )

    return get_lifecycle(incident_id) or {}


@omium_trace("pentiq.execute_incident", span_type="workflow", component="executor")
async def execute_incident(incident_id: str) -> dict[str, Any]:
    set_omium_execution(incident_id)
    incident = get_incident(incident_id)
    if not incident:
        raise ValueError("Incident not found")
    decision = get_governance_decision(incident_id)
    if not decision:
        raise ValueError("Governance decision not found")
    if not decision.get("execution_allowed"):
        record_event(
            "execution_blocked",
            "executor",
            "Executor blocked because governance did not allow execution.",
            incident_id,
            decision,
        )
        return {"status": "blocked", "reason": "governance_denied_execution"}

    existing_actions = get_tool_actions(incident_id)
    existing_report = get_report(incident_id)
    if existing_actions and existing_report and str(incident.get("status", "")).startswith("executed"):
        record_event(
            "execution_idempotent_return",
            "executor",
            "Executor returned existing completed side effects instead of repeating tool calls.",
            incident_id,
            {"tool_actions": len(existing_actions), "report": existing_report.get("path")},
        )
        return get_lifecycle(incident_id) or {}

    agent_outputs = get_agent_outputs(incident_id)
    draft_report, _ = render_report(incident, agent_outputs, decision, [])
    github_result = await create_issue(incident, decision, draft_report)
    alert_result = await send_alert(incident, decision)

    actions = [
        ("github", "create_issue", github_result),
        ("webhook", "send_alert", alert_result),
    ]
    stored_actions: list[dict[str, Any]] = []
    for tool, action, result in actions:
        stored = {
            "action_id": new_id("ACT"),
            "incident_id": incident_id,
            "tool": tool,
            "action": action,
            "status": result["status"],
            "external_reference": result.get("external_reference"),
            "result": result,
            "created_at": utc_now(),
        }
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO tool_actions (
                    action_id, incident_id, tool, action, status,
                    external_reference, result_json, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    stored["action_id"],
                    incident_id,
                    tool,
                    action,
                    stored["status"],
                    stored["external_reference"],
                    json_dumps(result),
                    stored["created_at"],
                ),
            )
        stored_actions.append(stored)
        event_type = "tool_call_completed" if result["status"] == "success" else "tool_call_failed"
        record_event(
            event_type,
            tool,
            f"{tool}.{action} returned {result['status']}.",
            incident_id,
            result,
        )

    final_report, report_path = render_report(incident, agent_outputs, decision, stored_actions)
    final_status = (
        "executed"
        if all(action["status"] == "success" for action in stored_actions)
        else "executed_with_tool_failures"
    )
    with connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO reports (incident_id, markdown, path, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (incident_id, final_report, report_path, utc_now()),
        )
        conn.execute(
            "UPDATE incidents SET status = ?, updated_at = ? WHERE incident_id = ?",
            (final_status, utc_now(), incident_id),
        )
    record_event(
        "report_generated",
        "report_tool",
        "Incident report generated.",
        incident_id,
        {"path": report_path},
    )

    return get_lifecycle(incident_id) or {}


@omium_trace("pentiq.run_execution_job", span_type="job", component="async_executor")
async def run_execution_job(job_id: str, incident_id: str) -> None:
    set_omium_execution(incident_id)
    update_job(job_id, "running", started=True)
    record_event(
        "async_job_started",
        "executor",
        "Async execution job started.",
        incident_id,
        {"job_id": job_id},
    )
    try:
        lifecycle = await execute_incident(incident_id)
        result = {
            "incident_id": incident_id,
            "status": lifecycle.get("incident", {}).get("status"),
            "tool_actions": len(lifecycle.get("tool_actions", [])),
            "report_generated": bool(lifecycle.get("report")),
        }
        update_job(job_id, "completed", result=result, completed=True)
        record_event(
            "async_job_completed",
            "executor",
            "Async execution job completed.",
            incident_id,
            {"job_id": job_id, **result},
        )
    except Exception as exc:
        update_job(job_id, "failed", error=str(exc), completed=True)
        record_event(
            "async_job_failed",
            "executor",
            "Async execution job failed.",
            incident_id,
            {"job_id": job_id, "error": str(exc)},
        )
