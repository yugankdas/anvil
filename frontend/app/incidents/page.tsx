"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { AlertTriangle } from "lucide-react"
import { StatusBadge } from "@/components/StatusBadge"
import { mockLifecycle, requestJson } from "@/lib/api"

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Record<string, any>[]>([mockLifecycle.incident])

  useEffect(() => {
    requestJson<Record<string, any>[]>("/incidents").then(setIncidents).catch(() => undefined)
  }, [])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex items-center gap-2">
          <AlertTriangle size={22} strokeWidth={3} />
          <h1 className="text-3xl font-black uppercase">Incidents</h1>
        </div>
      </header>
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {incidents.map((incident) => (
          <Link key={incident.incident_id} href={`/incidents/${incident.incident_id}`} className="panel block p-4 transition hover:-translate-x-1 hover:-translate-y-1">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-black uppercase text-paper/50">{incident.service}</p>
                <h2 className="mt-1 text-2xl font-black">{incident.incident_id}</h2>
              </div>
              <StatusBadge label={incident.status || "received"} tone="warn" />
            </div>
            <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
              <div className="border-2 border-paper/40 p-3">
                <dt className="text-xs uppercase text-paper/50">Severity</dt>
                <dd className="font-black uppercase">{incident.severity}</dd>
              </div>
              <div className="border-2 border-paper/40 p-3">
                <dt className="text-xs uppercase text-paper/50">Latency</dt>
                <dd className="font-black text-amber">{incident.latency_ms}ms</dd>
              </div>
            </dl>
          </Link>
        ))}
      </section>
    </main>
  )
}
