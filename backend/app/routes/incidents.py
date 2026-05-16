from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.models.incident import IncidentIn, IncidentOutcomeIn
from app.services.jobs import create_execution_job, get_job, list_jobs
from app.services.memory import record_outcome
from app.services.orchestrator import (
    execute_incident,
    get_governance_decision,
    get_incident,
    get_lifecycle,
    get_memory_records,
    get_report,
    get_tool_actions,
    list_incidents,
    process_incident,
    run_execution_job,
)

router = APIRouter()


@router.post("/webhook/incident")
async def trigger_incident(payload: IncidentIn):
    return await process_incident(payload.model_dump())


@router.get("/incidents")
def incidents():
    return list_incidents()


@router.get("/incidents/{incident_id}")
def incident_detail(incident_id: str):
    lifecycle = get_lifecycle(incident_id)
    if not lifecycle:
        raise HTTPException(status_code=404, detail="Incident not found")
    return lifecycle


@router.get("/incidents/{incident_id}/governance")
def incident_governance(incident_id: str):
    decision = get_governance_decision(incident_id)
    if not decision:
        raise HTTPException(status_code=404, detail="Governance decision not found")
    return decision


@router.post("/incidents/{incident_id}/execute")
async def execute(incident_id: str):
    try:
        return await execute_incident(incident_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/incidents/{incident_id}/execute-async")
async def execute_async(incident_id: str, background_tasks: BackgroundTasks):
    incident = get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    job = create_execution_job(incident_id)
    background_tasks.add_task(run_execution_job, job["job_id"], incident_id)
    return job


@router.get("/incidents/{incident_id}/jobs")
def incident_jobs(incident_id: str):
    return list_jobs(incident_id)


@router.get("/jobs/{job_id}")
def job_detail(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/incidents/{incident_id}/actions")
def incident_actions(incident_id: str):
    return get_tool_actions(incident_id)


@router.get("/incidents/{incident_id}/report")
def incident_report(incident_id: str):
    report = get_report(incident_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.post("/incidents/{incident_id}/outcome")
def submit_outcome(incident_id: str, payload: IncidentOutcomeIn):
    incident = get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return record_outcome(incident, payload.model_dump())


@router.get("/memory/incidents")
def memory():
    return get_memory_records()
