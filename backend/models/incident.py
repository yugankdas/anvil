import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime
from database.engine import Base

class Incident(Base):
    __tablename__ = "incidents"

    incident_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    service = Column(String, index=True)
    severity = Column(String)
    symptom = Column(String)
    latency_ms = Column(Integer)
    deployment_id = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="DETECTED")
