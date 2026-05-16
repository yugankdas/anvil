from __future__ import annotations

from pydantic import BaseModel


class AgentState(BaseModel):
    agent: str
    trust_score: float
    authority_weight: float
    veto_power: bool
    context_multiplier: float
    last_prediction: str | None = None
    correctness_history: list[dict] = []


class AgentOutput(BaseModel):
    incident_id: str
    agent: str
    position: str
    confidence: float
    reasoning_summary: str

