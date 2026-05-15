from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class AgentState(BaseModel):
    name: str
    status: str
    trust_score: float

# In a real app, this might come from a DB or memory. 
# For V1, we just return a static list of the 5 agents. 
# Their individual incident states are stored in AgentOutput.
@router.get("/agents/state")
def get_agents_state():
    return [
        {"name": "Planner", "status": "ACTIVE", "trust_score": 0.95},
        {"name": "Risk", "status": "ACTIVE", "trust_score": 0.88},
        {"name": "Reliability", "status": "ACTIVE", "trust_score": 0.92},
        {"name": "Governance", "status": "ACTIVE", "trust_score": 0.99},
        {"name": "Executor", "status": "IDLE", "trust_score": 0.90},
    ]
