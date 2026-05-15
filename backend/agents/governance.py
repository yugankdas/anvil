from typing import Dict, Any
from agents.base import BaseAgent

class GovernanceAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Governance"

    def process(self, incident: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        risk_status = context.get("Risk", {}).get("status", "")
        reliability_status = context.get("Reliability", {}).get("status", "")
        planner_position = context.get("Planner", {}).get("position", "")

        confidence = 0.95
        
        if risk_status == "dissenting":
            status = "modified"
            position = "Rollback blocked. Diagnostics approved."
            reasoning = "Overriding planner due to unacceptable risk. Proceeding with diagnostic path."
        elif reliability_status == "proposed":
            status = "modified"
            position = "Execution paused for additional diagnostics."
            reasoning = "Reliability constraints require more information."
        else:
            status = "approved"
            position = f"Approved: {planner_position}"
            reasoning = "Consensus reached. Action complies with operational directives."

        return {
            "position": position,
            "confidence": confidence,
            "reasoning_summary": reasoning,
            "status": status
        }
