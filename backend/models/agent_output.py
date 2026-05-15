from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from database.engine import Base

class AgentOutput(Base):
    __tablename__ = "agent_outputs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    incident_id = Column(String, ForeignKey("incidents.incident_id"))
    agent = Column(String, index=True)
    position = Column(String)
    confidence = Column(Float)
    reasoning_summary = Column(String)
    status = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
