import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from database.engine import Base

class TraceEvent(Base):
    __tablename__ = "trace_events"

    event_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id = Column(String, ForeignKey("incidents.incident_id"))
    actor = Column(String, index=True)
    event_type = Column(String)
    message = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
