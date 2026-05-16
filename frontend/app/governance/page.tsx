"use client"

import { useEffect, useState } from "react"
import { Gavel } from "lucide-react"
import { GovernanceGraph } from "@/components/GovernanceGraph"
import { VoteChart } from "@/components/VoteChart"
import { mockLifecycle, requestJson, type Lifecycle } from "@/lib/api"

export default function GovernancePage() {
  const [lifecycle, setLifecycle] = useState<Lifecycle>(mockLifecycle)

  useEffect(() => {
    requestJson<Lifecycle>("/incidents/INC-142").then(setLifecycle).catch(() => undefined)
  }, [])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex items-center gap-2">
          <Gavel size={22} strokeWidth={3} />
          <h1 className="text-3xl font-black uppercase">Governance Graph</h1>
        </div>
        <p className="mt-2 text-sm text-paper/65">
          Proposal, dissent, reliability gate, weighted authority, veto evaluation, and executor action change.
        </p>
      </header>

      <div className="grid min-w-0 gap-5 xl:grid-cols-[minmax(0,1.4fr)_minmax(280px,0.6fr)]">
        <GovernanceGraph governance={lifecycle.governance} />
        <VoteChart votes={lifecycle.governance?.weighted_votes} />
      </div>

      <section className="panel mt-5 p-4">
        <h2 className="mb-4 text-sm font-black uppercase">Vetoes</h2>
        <div className="grid gap-3 md:grid-cols-2">
          {(lifecycle.governance?.vetoes || []).map((veto: Record<string, any>) => (
            <div key={`${veto.agent}-${veto.blocks}`} className="border-2 border-redline p-3">
              <p className="text-xs font-black uppercase text-redline">{veto.agent}</p>
              <p className="mt-2 text-sm leading-6">{veto.reason}</p>
              <p className="mt-3 text-xs font-black uppercase text-paper/50">Blocks: {veto.blocks}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  )
}
