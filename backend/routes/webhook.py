from fastapi import APIRouter, Depends, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database.engine import get_db
from models.incident import Incident
from orchestrator.runtime import process_incident

router = APIRouter()

class IncidentPayload(BaseModel):
    service: str
    severity: str
    symptom: str
    latency_ms: int
    deployment_id: str | None = None

@router.post("/webhook/incident")
async def receive_incident(
    payload: IncidentPayload, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Create incident record
    db_incident = Incident(
        service=payload.service,
        severity=payload.severity,
        symptom=payload.symptom,
        latency_ms=payload.latency_ms,
        deployment_id=payload.deployment_id
    )
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)

    # Trigger orchestrator in background
    background_tasks.add_task(process_incident, db_incident.incident_id)

    return {"status": "received", "incident_id": db_incident.incident_id}
