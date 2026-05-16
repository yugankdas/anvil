from __future__ import annotations

from fastapi import APIRouter

from app.database import connect, json_loads

router = APIRouter()


@router.get("/agents/state")
def agent_state():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM agent_states ORDER BY agent").fetchall()
    items = []
    for row in rows:
        item = dict(row)
        item["veto_power"] = bool(item["veto_power"])
        item["correctness_history"] = json_loads(item.pop("correctness_history_json"), [])
        items.append(item)
    return items

