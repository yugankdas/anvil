from typing import Dict, Any
from agents.base import BaseAgent

class RiskAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Risk"

    def process(self, incident: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        severity = incident.severity.upper()
        latency = incident.latency_ms
        planner_position = context.get("Planner", {}).get("position", "")

        status = "approved"
        confidence = 0.88
        reasoning = "Risk levels within acceptable parameters."
        
        if "rollback" in planner_position.lower():
            status = "dissenting"
            confidence = 0.74
            reasoning = "Rollback may destabilize billing dependency. High risk detected."
        elif latency > 5000:
            status = "dissenting"
            confidence = 0.81
            reasoning = "Extreme latency suggests cascading failure; targeted remediation is too risky."

        return {
            "position": "Action blocked due to risk." if status == "dissenting" else "Proceed with caution.",
            "confidence": confidence,
            "reasoning_summary": reasoning,
            "status": status
        }
