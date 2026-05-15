export type IncidentStatus = 'DETECTED' | 'PROCESSING' | 'DECIDED' | 'EXECUTING' | 'RESOLVED';
export type AgentStatus = 'IDLE' | 'ACTIVE' | 'DISSENTING' | 'APPROVED' | 'EXECUTING' | 'BLOCKED';

export interface Incident {
  incident_id: string;
  service: string;
  severity: string;
  symptom: string;
  latency_ms: number;
  deployment_id?: string;
  timestamp: string;
  status: IncidentStatus;
}

export interface AgentOutput {
  id?: number;
  incident_id: string;
  agent: string;
  position: string;
  confidence: number;
  reasoning_summary: string;
  status: string;
  timestamp?: string;
}

export interface TraceEvent {
  event_id?: string;
  incident_id: string;
  actor: string;
  event_type: string;
  message: string;
  created_at?: string;
}

export interface AgentState {
  name: string;
  status: AgentStatus;
  trust_score: number;
}
