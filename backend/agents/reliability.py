from typing import Dict, Any
from agents.base import BaseAgent

class ReliabilityAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "Reliability"

    def process(self, incident: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        severity = incident.severity.upper()
        risk_status = context.get("Risk", {}).get("status", "")
        
        status = "approved"
        confidence = 0.90
        reasoning = "System dependencies are stable. Safe to proceed."

        if risk_status == "dissenting":
            status = "proposed"
            confidence = 0.85
            reasoning = "Additional diagnostics required before proceeding due to risk flags."
        elif severity == "HIGH":
            confidence = 0.75
            reasoning = "Elevated severity requires strict monitoring post-execution."

        return {
            "position": "System stability validated." if status == "approved" else "Hold for diagnostics.",
            "confidence": confidence,
            "reasoning_summary": reasoning,
            "status": status
        }
