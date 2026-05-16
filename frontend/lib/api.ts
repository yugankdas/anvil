export const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000"

export type Lifecycle = {
  incident: Record<string, any>
  agent_outputs: Record<string, any>[]
  governance: Record<string, any> | null
  tool_actions: Record<string, any>[]
  report: Record<string, any> | null
  trace_events: Record<string, any>[]
  jobs?: Record<string, any>[]
}

export async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {})
    },
    cache: "no-store"
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || `Request failed: ${response.status}`)
  }
  return response.json() as Promise<T>
}

export const demoIncident = {
  incident_id: "INC-142",
  service: "payment-api",
  severity: "high",
  symptom: "latency spike after deployment",
  latency_ms: 950,
  deployment_id: "deploy_142",
  timestamp: "2026-05-15T10:30:00+05:30"
}

export const secondIncident = {
  incident_id: "INC-143",
  service: "payment-api",
  severity: "high",
  symptom: "second latency spike after deployment",
  latency_ms: 910,
  deployment_id: "deploy_143",
  timestamp: "2026-05-15T11:15:00+05:30"
}

export const demoOutcome = {
  outcome: "partial_failure",
  recovery_time_minutes: 38,
  lesson:
    "Diagnostics-first delayed recovery. Risk correctly warned about rollback dependency, but Reliability approval was needed earlier.",
  agents_correct: ["risk", "reliability"],
  agents_incorrect: ["planner"]
}

export const mockLifecycle: Lifecycle = {
  incident: {
    ...demoIncident,
    status: "awaiting_execution",
    created_at: "2026-05-15T10:30:00+05:30",
    updated_at: "2026-05-15T10:31:00+05:30"
  },
  agent_outputs: [
    {
      agent: "planner",
      position: "Rollback latest deployment immediately, then diagnose residual latency.",
      confidence: 0.78,
      reasoning_summary:
        "Latency crossed the high-severity threshold after a deployment, so fastest recovery is likely rollback.",
      proposed_action: "rollback_now",
      vote: "rollback_now"
    },
    {
      agent: "risk",
      position: "Dissent: block immediate rollback until billing and dependency safety are checked.",
      confidence: 0.86,
      reasoning_summary: "Payment rollback can cascade into billing reconciliation paths.",
      risk_level: "high",
      failure_probability: 0.83,
      dissent: true,
      veto_request: true,
      vote: "diagnostics_first"
    },
    {
      agent: "reliability",
      position: "Require reliability gate before any destructive operational change.",
      confidence: 0.83,
      stability_score: 0.52,
      veto_request: true,
      vote: "diagnostics_first"
    },
    {
      agent: "governance",
      position: "Governance changed execution path to diagnostics_first after agent dissent.",
      confidence: 0.88,
      provisional_decision: "diagnostics_first"
    },
    {
      agent: "executor",
      position: "Action pending: create incident ticket, send alert, and generate diagnostics report.",
      confidence: 0.79,
      approved_action: "diagnostics_first"
    }
  ],
  governance: {
    decision: "diagnostics_first",
    execution_allowed: true,
    planner_proposed: "rollback_now",
    executor_changed_action: true,
    rollback_blocked: true,
    safe_actions_only: true,
    weighted_votes: {
      diagnostics_first: 0.71,
      rollback_now: 0.29
    },
    vetoes: [
      {
        agent: "risk",
        reason: "Rollback may desynchronize payment-api from billing dependency.",
        blocks: "rollback_now"
      },
      {
        agent: "reliability",
        reason: "Latency instability requires dependency and rollback safety checks.",
        blocks: "destructive_actions"
      }
    ],
    authority: {
      planner: { trust_score: 0.72, context_multiplier: 0.85, effective_authority: 0.153 },
      risk: { trust_score: 0.82, context_multiplier: 1.25, effective_authority: 0.3588 },
      reliability: { trust_score: 0.78, context_multiplier: 1.3, effective_authority: 0.3042 }
    },
    executor_instruction:
      "Create issue, send alert, generate diagnostics report. Rollback remains blocked."
  },
  tool_actions: [
    {
      tool: "github",
      action: "create_issue",
      status: "success",
      external_reference: "github_issue_sim_INC-142"
    },
    {
      tool: "webhook",
      action: "send_alert",
      status: "success",
      external_reference: "alert_sim_INC-142"
    }
  ],
  report: {
    markdown: "# Pentiq Incident Report: INC-142\n\nGovernance selected diagnostics_first."
  },
  jobs: [],
  trace_events: [
    {
      event_id: "EVT-001",
      event_type: "webhook_received",
      actor: "webhook",
      message: "Incident webhook received by Pentiq.",
      created_at: "2026-05-15T10:30:00+05:30"
    },
    {
      event_id: "EVT-002",
      event_type: "governance_decision",
      actor: "governance",
      message: "Governance selected diagnostics_first.",
      created_at: "2026-05-15T10:30:05+05:30"
    }
  ]
}
