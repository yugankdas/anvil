from __future__ import annotations

from fastapi import APIRouter

from app.governance.constitution import list_constitution, propose_amendment, rollback_to_version
from app.models.constitution import AmendmentIn, ConstitutionRollbackIn
from app.services.tracing import record_event

router = APIRouter()


@router.get("/constitution")
def constitution():
    return list_constitution()


@router.post("/constitution/amend")
def amend(payload: AmendmentIn):
    amendment = propose_amendment(
        text=payload.text,
        condition=payload.condition,
        effect=payload.effect,
        created_by=payload.created_by,
    )
    record_event(
        "constitution_amended",
        payload.created_by,
        f"Constitution amended: {payload.text}",
        metadata=amendment,
    )
    return amendment


@router.post("/constitution/rollback")
def rollback(payload: ConstitutionRollbackIn):
    updated = rollback_to_version(payload.version)
    record_event(
        "constitution_rolled_back",
        "governance",
        f"Constitution rolled back to version {payload.version}.",
        metadata=updated,
    )
    return updated

