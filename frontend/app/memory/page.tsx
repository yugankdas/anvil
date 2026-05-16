"use client"

import { useEffect, useState } from "react"
import { Database } from "lucide-react"
import { requestJson } from "@/lib/api"

export default function MemoryPage() {
  const [records, setRecords] = useState<Record<string, any>[]>([])

  useEffect(() => {
    requestJson<Record<string, any>[]>("/memory/incidents").then(setRecords).catch(() => undefined)
  }, [])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex items-center gap-2">
          <Database size={22} strokeWidth={3} />
          <h1 className="text-3xl font-black uppercase">Memory</h1>
        </div>
      </header>
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {records.map((record) => (
          <article key={record.memory_id} className="panel p-4">
            <p className="text-xs font-black uppercase text-cyan">{record.pattern}</p>
            <h2 className="mt-2 text-xl font-black uppercase">{record.incident_id}</h2>
            <p className="mt-3 text-sm leading-6 text-paper/75">{record.lesson}</p>
            <p className="mt-4 border-2 border-paper/40 px-3 py-2 text-xs font-black uppercase text-amber">
              {record.decision} {" -> "} {record.outcome}
            </p>
          </article>
        ))}
        {!records.length ? <p className="text-sm text-paper/60">Run an outcome evaluation to create institutional memory.</p> : null}
      </section>
    </main>
  )
}
