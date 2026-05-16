from __future__ import annotations

from typing import Any

from app.database import connect, json_dumps, json_loads, new_id, utc_now


def create_execution_job(incident_id: str, job_type: str = "execute_incident") -> dict[str, Any]:
    job = {
        "job_id": new_id("JOB"),
        "incident_id": incident_id,
        "job_type": job_type,
        "status": "queued",
        "result": {},
        "error": None,
        "created_at": utc_now(),
        "started_at": None,
        "completed_at": None,
    }
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO execution_jobs (
                job_id, incident_id, job_type, status, result_json, error,
                created_at, started_at, completed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job["job_id"],
                incident_id,
                job_type,
                job["status"],
                json_dumps(job["result"]),
                job["error"],
                job["created_at"],
                job["started_at"],
                job["completed_at"],
            ),
        )
    return job


def update_job(
    job_id: str,
    status: str,
    result: dict[str, Any] | None = None,
    error: str | None = None,
    started: bool = False,
    completed: bool = False,
) -> dict[str, Any] | None:
    updates = ["status = ?", "result_json = ?", "error = ?"]
    values: list[Any] = [status, json_dumps(result or {}), error]
    if started:
        updates.append("started_at = ?")
        values.append(utc_now())
    if completed:
        updates.append("completed_at = ?")
        values.append(utc_now())
    values.append(job_id)
    with connect() as conn:
        conn.execute(f"UPDATE execution_jobs SET {', '.join(updates)} WHERE job_id = ?", values)
    return get_job(job_id)


def get_job(job_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM execution_jobs WHERE job_id = ?", (job_id,)).fetchone()
    if not row:
        return None
    item = dict(row)
    item["result"] = json_loads(item.pop("result_json"), {})
    return item


def list_jobs(incident_id: str | None = None) -> list[dict[str, Any]]:
    with connect() as conn:
        if incident_id:
            rows = conn.execute(
                "SELECT * FROM execution_jobs WHERE incident_id = ? ORDER BY created_at DESC",
                (incident_id,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM execution_jobs ORDER BY created_at DESC LIMIT 100").fetchall()
    jobs = []
    for row in rows:
        item = dict(row)
        item["result"] = json_loads(item.pop("result_json"), {})
        jobs.append(item)
    return jobs

