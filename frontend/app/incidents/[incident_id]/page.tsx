"use client"

import { useEffect, useMemo, useState } from "react"
import Link from "next/link"
import { useParams } from "next/navigation"
import { ArrowLeft, FileText } from "lucide-react"
import { AgentCard } from "@/components/AgentCard"
import { GovernanceGraph } from "@/components/GovernanceGraph"
import { IncidentTimeline } from "@/components/IncidentTimeline"
import { JobPanel } from "@/components/JobPanel"
import { ReportPreview } from "@/components/ReportPreview"
import { StatusBadge } from "@/components/StatusBadge"
import { VoteChart } from "@/components/VoteChart"
import { Lifecycle, mockLifecycle, requestJson } from "@/lib/api"

export default function IncidentDetailPage() {
  const params = useParams<{ incident_id: string }>()
  const incidentId = params.incident_id
  const [lifecycle, setLifecycle] = useState<Lifecycle>(mockLifecycle)
  const [apiOnline, setApiOnline] = useState(false)

  useEffect(() => {
    requestJson<Lifecycle>(`/incidents/${incidentId}`)
      .then((detail) => {
        setLifecycle(detail)
        setApiOnline(true)
      })
      .catch(() => setApiOnline(false))
  }, [incidentId])

  const outputsByAgent = useMemo(() => {
    const seen = new Map<string, Record<string, any>>()
    for (const output of lifecycle.agent_outputs || []) {
      seen.set(output.agent, output)
    }
    return ["planner", "risk", "reliability", "governance", "executor"]
      .map((agent) => seen.get(agent))
      .filter(Boolean) as Record<string, any>[]
  }, [lifecycle.agent_outputs])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <Link href="/incidents" className="mb-3 inline-flex items-center gap-2 text-xs font-black uppercase text-cyan">
              <ArrowLeft size={14} strokeWidth={3} />
              Incidents
            </Link>
            <h1 className="text-3xl font-black uppercase">{lifecycle.incident.incident_id}</h1>
            <p className="mt-2 text-sm text-paper/65">{lifecycle.incident.service} / {lifecycle.incident.symptom}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <StatusBadge label={apiOnline ? "API Online" : "Fallback"} tone={apiOnline ? "ok" : "warn"} />
            <StatusBadge label={lifecycle.incident.status || "received"} tone="warn" />
          </div>
        </div>
      </header>

      <div className="grid min-w-0 gap-5 xl:grid-cols-[minmax(0,1.2fr)_minmax(280px,0.8fr)]">
        <GovernanceGraph governance={lifecycle.governance} />
        <section className="panel p-4">
          <div className="mb-4 flex items-center gap-2">
            <FileText size={18} strokeWidth={3} />
            <h2 className="text-sm font-black uppercase">Incident Payload</h2>
          </div>
          <pre className="max-w-full overflow-auto whitespace-pre-wrap break-all border-2 border-paper/40 bg-ink p-3 text-xs leading-5">
            {JSON.stringify(lifecycle.incident, null, 2)}
          </pre>
        </section>
      </div>

      <section className="mt-5 grid min-w-0 grid-cols-[repeat(auto-fit,minmax(min(100%,220px),1fr))] gap-4">
        {outputsByAgent.map((output) => (
          <AgentCard key={output.agent} output={output} authority={lifecycle.governance?.authority?.[output.agent]} />
        ))}
      </section>

      <section className="mt-5 grid min-w-0 gap-5 xl:grid-cols-2">
        <VoteChart votes={lifecycle.governance?.weighted_votes} />
        <JobPanel jobs={lifecycle.jobs || []} />
      </section>

      <section className="mt-5 grid min-w-0 gap-5 xl:grid-cols-2">
        <IncidentTimeline events={lifecycle.trace_events || []} />
        <ReportPreview report={lifecycle.report} />
      </section>
    </main>
  )
}
