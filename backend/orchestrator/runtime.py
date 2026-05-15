import asyncio
from sqlalchemy.orm import Session
from database.engine import SessionLocal
from models.incident import Incident
from models.agent_output import AgentOutput
from models.trace_event import TraceEvent
from websocket.manager import manager

from agents.planner import PlannerAgent
from agents.risk import RiskAgent
from agents.reliability import ReliabilityAgent
from agents.governance import GovernanceAgent
from agents.executor import ExecutorAgent

agents = [
    PlannerAgent(),
    RiskAgent(),
    ReliabilityAgent(),
    GovernanceAgent(),
    ExecutorAgent()
]

async def process_incident(incident_id: str):
    db = SessionLocal()
    try:
        incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
        if not incident:
            return

        # Announce incident
        incident.status = "PROCESSING"
        db.commit()
        await manager.broadcast("incident_update", {"incident_id": incident_id, "status": "PROCESSING"})
        
        # Log entry trace
        trace = TraceEvent(incident_id=incident_id, actor="System", event_type="incident_started", message=f"Incident {incident_id} entered governance runtime.")
        db.add(trace)
        db.commit()
        await manager.broadcast("trace_event", {"incident_id": incident_id, "actor": "System", "event_type": "incident_started", "message": trace.message})

        context = {}

        for agent in agents:
            # Simulate agent processing time
            await asyncio.sleep(1.5)
            
            # Announce agent active
            await manager.broadcast("agent_state", {"agent": agent.name, "status": "ACTIVE"})
            
            output_dict = agent.process(incident, context)
            context[agent.name] = output_dict
            
            # Save output
            agent_output = AgentOutput(
                incident_id=incident_id,
                agent=agent.name,
                position=output_dict["position"],
                confidence=output_dict["confidence"],
                reasoning_summary=output_dict["reasoning_summary"],
                status=output_dict["status"]
            )
            db.add(agent_output)
            db.commit()
            
            # Trace event
            trace = TraceEvent(
                incident_id=incident_id,
                actor=agent.name,
                event_type="agent_decision",
                message=f"[{agent.name}] {output_dict['position']} (Status: {output_dict['status']})"
            )
            db.add(trace)
            db.commit()
            
            # Broadcast output and trace
            await manager.broadcast("agent_output", {"incident_id": incident_id, "agent": agent.name, **output_dict})
            await manager.broadcast("trace_event", {"incident_id": incident_id, "actor": agent.name, "event_type": "agent_decision", "message": trace.message})
            
            # Announce agent idle
            await manager.broadcast("agent_state", {"agent": agent.name, "status": "IDLE"})

        # Finalize incident
        incident.status = "DECIDED"
        db.commit()
        await manager.broadcast("incident_update", {"incident_id": incident_id, "status": "DECIDED"})
        
    finally:
        db.close()
