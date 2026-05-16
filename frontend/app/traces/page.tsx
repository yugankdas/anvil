"use client"

import { useEffect, useState } from "react"
import { Activity } from "lucide-react"
import { TracePanel } from "@/components/TracePanel"
import { mockLifecycle, requestJson } from "@/lib/api"

export default function TracesPage() {
  const [events, setEvents] = useState<Record<string, any>[]>(mockLifecycle.trace_events)

  useEffect(() => {
    requestJson<Record<string, any>[]>("/traces").then(setEvents).catch(() => undefined)
  }, [])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex items-center gap-2">
          <Activity size={22} strokeWidth={3} />
          <h1 className="text-3xl font-black uppercase">Traces</h1>
        </div>
      </header>
      <div className="max-w-5xl">
        <TracePanel events={events} />
      </div>
    </main>
  )
}
