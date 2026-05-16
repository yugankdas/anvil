from __future__ import annotations

from pydantic import BaseModel, Field


class IncidentIn(BaseModel):
    incident_id: str = Field(..., examples=["INC-142"])
    service: str = Field(..., examples=["payment-api"])
    severity: str = Field(..., examples=["high"])
    symptom: str | None = Field(None, examples=["latency spike after deployment"])
    latency_ms: int | None = Field(None, ge=0, examples=[950])
    deployment_id: str | None = Field(None, examples=["deploy_142"])
    timestamp: str | None = None


class IncidentOutcomeIn(BaseModel):
    outcome: str = Field(..., examples=["partial_failure"])
    recovery_time_minutes: int | None = Field(None, ge=0, examples=[38])
    lesson: str
    agents_correct: list[str] = Field(default_factory=list)
    agents_incorrect: list[str] = Field(default_factory=list)


class IncidentRecord(BaseModel):
    incident_id: str
    service: str
    severity: str
    symptom: str | None = None
    latency_ms: int | None = None
    deployment_id: str | None = None
    status: str
    payload: dict
    created_at: str
    updated_at: str

