from __future__ import annotations

from pydantic import BaseModel


class TraceEvent(BaseModel):
    event_id: str
    incident_id: str | None
    event_type: str
    actor: str
    message: str
    metadata: dict
    created_at: str

