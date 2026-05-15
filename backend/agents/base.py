import abc
from typing import Dict, Any

class BaseAgent(abc.ABC):
    def __init__(self):
        pass

    @property
    @abc.abstractmethod
    def name(self) -> str:
        pass

    @abc.abstractmethod
    def process(self, incident: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the incident and return a structured output.
        Returns dict with:
        - position: str
        - confidence: float
        - reasoning_summary: str
        - status: str (e.g., 'approved', 'dissenting', 'proposed')
        """
        pass
