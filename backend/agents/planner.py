from typing import Dict, Any
from agents.base import BaseAgent

class PlannerAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Planner"

    def process(self, incident: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        severity = incident.severity.upper()
        symptom = incident.symptom.lower()
        
        position = "Standard remediation workflow proposed."
        confidence = 0.85
        reasoning = "Symptom mapped to known operational runbooks."
        
        if severity == "CRITICAL":
            position = "Immediate rollback and diagnostic capture proposed."
            confidence = 0.92
            reasoning = "Critical severity requires immediate mitigation."
        elif "latency" in symptom:
            position = "Scale up compute resources and investigate database locks."
            confidence = 0.78
            reasoning = "High latency usually correlates with resource exhaustion."

        return {
            "position": position,
            "confidence": confidence,
            "reasoning_summary": reasoning,
            "status": "proposed"
        }
