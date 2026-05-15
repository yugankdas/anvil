from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.engine import get_db
from models.incident import Incident
from models.agent_output import AgentOutput
from models.trace_event import TraceEvent

router = APIRouter()

@router.get("/incidents")
def list_incidents(db: Session = Depends(get_db)):
    incidents = db.query(Incident).order_by(Incident.timestamp.desc()).all()
    return incidents

@router.get("/incidents/{incident_id}")
def get_incident(incident_id: str, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    outputs = db.query(AgentOutput).filter(AgentOutput.incident_id == incident_id).order_by(AgentOutput.id).all()
    events = db.query(TraceEvent).filter(TraceEvent.incident_id == incident_id).order_by(TraceEvent.created_at).all()
    
    return {
        "incident": incident,
        "agent_outputs": outputs,
        "trace_events": events
    }
