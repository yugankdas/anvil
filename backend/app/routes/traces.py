from __future__ import annotations

from fastapi import APIRouter

from app.services.orchestrator import get_trace_events

router = APIRouter()


@router.get("/traces")
def traces():
    return get_trace_events()


@router.get("/incidents/{incident_id}/traces")
def incident_traces(incident_id: str):
    return get_trace_events(incident_id)

