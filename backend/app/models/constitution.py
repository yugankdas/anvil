from __future__ import annotations

from pydantic import BaseModel


class AmendmentIn(BaseModel):
    text: str
    condition: str
    effect: str
    created_by: str = "governance_agent"


class ConstitutionRollbackIn(BaseModel):
    version: int

