"use client"

import { useEffect, useMemo, useState } from "react"
import { motion } from "framer-motion"
import { AlertTriangle, BookOpen, Database, GitPullRequestArrow, Play, RotateCcw, ShieldCheck, Siren, TimerReset } from "lucide-react"
import { AgentCard } from "@/components/AgentCard"
import { ConstitutionPanel } from "@/components/ConstitutionPanel"
import { GovernanceGraph } from "@/components/GovernanceGraph"
import { IntegrationStatus } from "@/components/IntegrationStatus"
import { IncidentTimeline } from "@/components/IncidentTimeline"
import { JobPanel } from "@/components/JobPanel"
import { ReportPreview } from "@/components/ReportPreview"
import { StatusBadge } from "@/components/StatusBadge"
import { TracePanel } from "@/components/TracePanel"
import { VoteChart } from "@/components/VoteChart"
import { Lifecycle, demoIncident, demoOutcome, mockLifecycle, requestJson, secondIncident } from "@/lib/api"

const nav = ["Dashboard", "Incidents", "Governance", "Agents", "Constitution", "Memory", "Traces"]

export default function Dashboard() {
  const [lifecycle, setLifecycle] = useState<Lifecycle>(mockLifecycle)
  const [agents, setAgents] = useState<Record<string, any>[]>([])
  const [constitution, setConstitution] = useState<Record<string, any> | null>(null)
  const [memory, setMemory] = useState<Record<string, any>[]>([])
  const [integrations, setIntegrations] = useState<Record<string, any> | null>(null)
  const [busy, setBusy] = useState<string | null>(null)
  const [apiOnline, setApiOnline] = useState(false)

  async function refresh(incidentId = lifecycle.incident.incident_id) {
    try {
      const [detail, agentState, rules, memoryRecords, integrationStatus] = await Promise.all([
        requestJson<Lifecycle>(`/incidents/${incidentId}`),
        requestJson<Record<string, any>[]>("/agents/state"),
        requestJson<Record<string, any>>("/constitution"),
        requestJson<Record<string, any>[]>("/memory/incidents"),
        requestJson<Record<string, any>>("/integrations/status")
      ])
      setLifecycle(detail)
      setAgents(agentState)
      setConstitution(rules)
      setMemory(memoryRecords)
      setIntegrations(integrationStatus)
      setApiOnline(true)
    } catch {
      setApiOnline(false)
    }
  }

  useEffect(() => {
    refresh("INC-142")
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function runAction(label: string, action: () => Promise<Lifecycle | Record<string, any>>) {
    setBusy(label)
    try {
      const result = await action()
      if ("incident" in result) {
        setLifecycle(result as Lifecycle)
      }
      setApiOnline(true)
      await refresh("incident" in result ? (result as Lifecycle).incident.incident_id : lifecycle.incident.incident_id)
    } catch {
      setApiOnline(false)
      setLifecycle(mockLifecycle)
    } finally {
      setBusy(null)
    }
  }

  const governance = lifecycle.governance
  const outputsByAgent = useMemo(() => {
    const seen = new Map<string, Record<string, any>>()
    for (const output of lifecycle.agent_outputs || []) {
      seen.set(output.agent, output)
    }
    return ["planner", "risk", "reliability", "governance", "executor"]
      .map((agent) => seen.get(agent))
      .filter(Boolean) as Record<string, any>[]
  }, [lifecycle.agent_outputs])

  const vetoCount = governance?.vetoes?.length || 0
  const changed = governance?.executor_changed_action
  const agentStateCards = useMemo<Record<string, any>[]>(
    () =>
      agents.length
        ? agents
        : Object.entries(governance?.authority || {}).map(([agent, state]) => ({
            agent,
            ...(state as Record<string, any>)
          })),
    [agents, governance]
  )

  return (
    <motion.main
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
      className="no-x-scroll min-h-screen text-paper"
    >
      <div className="grid min-h-screen w-full max-w-full grid-cols-1 overflow-x-hidden lg:grid-cols-[240px_minmax(0,1fr)] 2xl:grid-cols-[240px_minmax(0,1fr)_minmax(300px,360px)]">
        <motion.aside
          initial={{ opacity: 0, x: -18 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
          className="min-w-0 border-b-2 border-paper/75 bg-ink p-4 lg:border-b-0 lg:border-r-2"
        >
          <div className="mb-8">
            <div className="inline-flex border-2 border-paper bg-lime px-3 py-2 text-2xl font-black uppercase text-ink">
              Pentiq
            </div>
            <p className="mt-4 text-sm font-bold text-paper/70">Self-governing AI for operational decisions.</p>
          </div>
          <nav className="space-y-2">
            {nav.map((item) => (
              <a
                key={item}
                href={item === "Dashboard" ? "/" : `/${item.toLowerCase()}`}
                className="flex items-center justify-between border-2 border-paper/25 px-3 py-2 font-mono text-sm font-black uppercase transition hover:border-lime hover:bg-lime hover:text-ink"
              >
                {item}
                <span className="h-2 w-2 bg-lime" />
              </a>
            ))}
          </nav>
        </motion.aside>

        <section className="min-w-0 overflow-x-hidden p-4 lg:p-5">
          <motion.header
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
            className="mb-5 grid min-w-0 gap-3 2xl:grid-cols-[minmax(0,1fr)_minmax(320px,520px)]"
          >
            <div className="panel p-4">
              <div className="flex flex-wrap items-center gap-2">
                <StatusBadge label={apiOnline ? "API Online" : "Demo Fallback"} tone={apiOnline ? "ok" : "warn"} />
                <StatusBadge label={`Constitution v${constitution?.current_version || 1}`} tone="cyan" />
                <StatusBadge label={vetoCount ? `${vetoCount} vetoes` : "No veto"} tone={vetoCount ? "danger" : "neutral"} />
                {changed ? <StatusBadge label="Executor Changed" tone="ok" /> : null}
              </div>
              <h1 className="mt-4 text-3xl font-black uppercase leading-tight md:text-5xl">
                Autonomous Incident Governance
              </h1>
              <p className="mt-3 max-w-3xl text-sm leading-6 text-paper/70">
                Payment API latency crosses 950ms after deployment. Agents debate risk, Reliability gates destructive actions, Governance issues a decision, and Executor acts only inside the approved boundary.
              </p>
            </div>

            <div className="panel grid min-w-0 gap-2 p-3 sm:grid-cols-2">
              <button
                className="brutal-button"
                disabled={Boolean(busy)}
                onClick={() =>
                  runAction("trigger", () =>
                    requestJson<Lifecycle>("/webhook/incident", {
                      method: "POST",
                      body: JSON.stringify(demoIncident)
                    })
                  )
                }
              >
                <Siren size={16} strokeWidth={3} />
                Trigger INC-142
              </button>
              <button
                className="brutal-button warn"
                disabled={Boolean(busy)}
                onClick={() => runAction("execute", () => requestJson<Lifecycle>(`/incidents/${lifecycle.incident.incident_id}/execute`, { method: "POST" }))}
              >
                <Play size={16} strokeWidth={3} />
                Execute
              </button>
              <button
                className="brutal-button secondary"
                disabled={Boolean(busy)}
                onClick={() =>
                  runAction("async", () =>
                    requestJson<Record<string, any>>(`/incidents/${lifecycle.incident.incident_id}/execute-async`, {
                      method: "POST"
                    })
                  )
                }
              >
                <TimerReset size={16} strokeWidth={3} />
                Async Job
              </button>
              <button
                className="brutal-button secondary"
                disabled={Boolean(busy)}
                onClick={() =>
                  runAction("outcome", () =>
                    requestJson<Record<string, any>>(`/incidents/${lifecycle.incident.incident_id}/outcome`, {
                      method: "POST",
                      body: JSON.stringify(demoOutcome)
                    })
                  )
                }
              >
                <BookOpen size={16} strokeWidth={3} />
                Learn
              </button>
              <button
                className="brutal-button danger"
                disabled={Boolean(busy)}
                onClick={() =>
                  runAction("second", () =>
                    requestJson<Lifecycle>("/webhook/incident", {
                      method: "POST",
                      body: JSON.stringify(secondIncident)
                    })
                  )
                }
              >
                <RotateCcw size={16} strokeWidth={3} />
                Second Run
              </button>
              {busy ? <p className="col-span-full text-xs font-black uppercase text-amber">Running {busy}...</p> : null}
            </div>
          </motion.header>

          <div className="grid min-w-0 gap-5 xl:grid-cols-[minmax(0,1.25fr)_minmax(280px,0.75fr)]">
            <GovernanceGraph governance={governance} />

            <section className="panel p-4">
              <div className="mb-4 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <AlertTriangle size={18} strokeWidth={3} />
                  <h2 className="font-mono text-sm font-black uppercase text-paper/55">Active Incident</h2>
                </div>
                <StatusBadge label={lifecycle.incident.status || "received"} tone="warn" />
              </div>
              <dl className="grid grid-cols-1 gap-3 text-sm min-[520px]:grid-cols-2">
                <div className="panel-subtle p-3">
                  <dt className="font-mono text-xs font-black uppercase text-paper/45">Incident</dt>
                  <dd className="mt-1 break-all text-lg font-black">{lifecycle.incident.incident_id}</dd>
                </div>
                <div className="panel-subtle p-3">
                  <dt className="font-mono text-xs font-black uppercase text-paper/45">Service</dt>
                  <dd className="mt-1 break-words text-lg font-black">{lifecycle.incident.service}</dd>
                </div>
                <div className="panel-subtle p-3">
                  <dt className="font-mono text-xs font-black uppercase text-paper/45">Latency</dt>
                  <dd className="mt-1 text-lg font-black text-lime">{lifecycle.incident.latency_ms}ms</dd>
                </div>
                <div className="panel-subtle p-3">
                  <dt className="font-mono text-xs font-black uppercase text-paper/45">Deploy</dt>
                  <dd className="mt-1 break-all text-lg font-black">{lifecycle.incident.deployment_id}</dd>
                </div>
              </dl>
              <div className="mt-4 border-2 border-lime bg-lime p-3 text-ink">
                <p className="font-mono text-xs font-black uppercase text-ink/55">Governance Decision</p>
                <p className="mt-2 text-2xl font-black uppercase">{governance?.decision || "pending"}</p>
                <p className="mt-2 text-sm font-semibold text-ink/70">{governance?.executor_instruction}</p>
              </div>
            </section>
          </div>

          <section className="mt-5 grid min-w-0 grid-cols-[repeat(auto-fit,minmax(min(100%,220px),1fr))] gap-4">
            {outputsByAgent.map((output) => (
              <AgentCard key={output.agent} output={output} authority={governance?.authority?.[output.agent]} />
            ))}
          </section>

          <section className="mt-5 grid min-w-0 gap-5 xl:grid-cols-2">
            <IncidentTimeline events={lifecycle.trace_events || []} />
            <VoteChart votes={governance?.weighted_votes} />
          </section>

          <section className="mt-5 grid min-w-0 gap-5 xl:grid-cols-2">
            <section className="panel p-4">
              <div className="mb-4 flex items-center gap-2">
                <GitPullRequestArrow size={18} strokeWidth={3} />
                <h2 className="font-mono text-sm font-black uppercase text-paper/55">Tool Actions</h2>
              </div>
              <div className="space-y-2">
                {(lifecycle.tool_actions || []).map((action, index) => (
                  <div key={action.action_id || index} className="flex min-w-0 items-center justify-between gap-3 border-2 border-paper/40 p-3">
                    <div className="min-w-0">
                      <p className="font-mono text-sm font-black uppercase">
                        {action.tool}::{action.action}
                      </p>
                      <p className="break-all font-mono text-xs text-paper/45">{action.external_reference}</p>
                    </div>
                    <StatusBadge label={action.status || "pending"} tone={action.status === "success" ? "ok" : "warn"} />
                  </div>
                ))}
                {!lifecycle.tool_actions?.length ? <p className="text-sm text-paper/60">Awaiting approved execution.</p> : null}
              </div>
            </section>
            <ReportPreview report={lifecycle.report} />
          </section>
        </section>

        <motion.aside
          initial={{ opacity: 0, x: 18 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1], delay: 0.08 }}
          className="min-w-0 space-y-5 border-t-2 border-paper/75 bg-ink p-4 lg:col-start-2 2xl:col-start-auto 2xl:border-l-2 2xl:border-t-0"
        >
          <IntegrationStatus status={integrations} />

          <JobPanel jobs={lifecycle.jobs || []} />

          <section className="panel p-4">
            <div className="mb-4 flex items-center gap-2">
              <ShieldCheck size={18} strokeWidth={3} />
              <h2 className="font-mono text-sm font-black uppercase text-paper/55">Agent State</h2>
            </div>
            <div className="space-y-3">
              {agentStateCards.map((agent) => (
                <div key={agent.agent} className="panel-subtle p-3">
                  <div className="mb-2 flex justify-between font-mono text-xs font-black uppercase">
                    <span>{agent.agent}</span>
                    <span>{Math.round((agent.trust_score || 0) * 100)}%</span>
                  </div>
                  <div className="h-3 border-2 border-paper/25 bg-ink">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${Math.round((agent.trust_score || 0) * 100)}%` }}
                      transition={{ duration: 0.65, ease: [0.22, 1, 0.36, 1] }}
                      className="h-full bg-lime"
                    />
                  </div>
                </div>
              ))}
            </div>
          </section>

          <ConstitutionPanel constitution={constitution} />

          <section className="panel p-4">
            <div className="mb-4 flex items-center gap-2">
              <Database size={18} strokeWidth={3} />
              <h2 className="font-mono text-sm font-black uppercase text-paper/55">Memory</h2>
            </div>
            <div className="space-y-2">
              {memory.slice(0, 3).map((record) => (
                <div key={record.memory_id} className="panel-subtle p-3">
                  <p className="font-mono text-xs font-black uppercase text-lime">{record.pattern}</p>
                  <p className="mt-1 text-sm leading-5 text-paper/75">{record.lesson}</p>
                </div>
              ))}
              {!memory.length ? <p className="text-sm text-paper/60">Outcome learning appears here after the Learn step.</p> : null}
            </div>
          </section>

          <TracePanel events={lifecycle.trace_events || []} />
        </motion.aside>
      </div>
    </motion.main>
  )
}
