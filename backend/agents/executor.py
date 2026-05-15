from typing import Dict, Any
from agents.base import BaseAgent

class ExecutorAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Executor"

    def process(self, incident: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        gov_status = context.get("Governance", {}).get("status", "")
        
        if gov_status == "approved":
            status = "executing"
            position = "Workflow dispatched successfully."
            reasoning = "Governance approval verified. External systems engaged."
        elif gov_status == "modified":
            status = "executing_modified"
            position = "Executing modified diagnostic workflow."
            reasoning = "Governance mandated diagnostic path."
        else:
            status = "blocked"
            position = "Execution aborted."
            reasoning = "Governance approval missing or vetoed."

        return {
            "position": position,
            "confidence": 0.99,
            "reasoning_summary": reasoning,
            "status": status
        }
