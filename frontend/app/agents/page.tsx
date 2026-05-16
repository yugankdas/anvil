"use client"

import { useEffect, useState } from "react"
import { ShieldCheck } from "lucide-react"
import { StatusBadge } from "@/components/StatusBadge"
import { requestJson } from "@/lib/api"

const fallback = [
  { agent: "planner", trust_score: 0.72, authority_weight: 0.25, veto_power: false },
  { agent: "risk", trust_score: 0.82, authority_weight: 0.35, veto_power: true },
  { agent: "reliability", trust_score: 0.78, authority_weight: 0.3, veto_power: true },
  { agent: "governance", trust_score: 0.8, authority_weight: 0.4, veto_power: false },
  { agent: "executor", trust_score: 0.7, authority_weight: 0.1, veto_power: false }
]

export default function AgentsPage() {
  const [agents, setAgents] = useState<Record<string, any>[]>(fallback)

  useEffect(() => {
    requestJson<Record<string, any>[]>("/agents/state").then(setAgents).catch(() => undefined)
  }, [])

  return (
    <main className="no-x-scroll min-h-screen bg-ink p-5 text-paper">
      <header className="panel mb-5 p-5">
        <div className="flex items-center gap-2">
          <ShieldCheck size={22} strokeWidth={3} />
          <h1 className="text-3xl font-black uppercase">Agents</h1>
        </div>
      </header>
      <section className="grid min-w-0 grid-cols-[repeat(auto-fit,minmax(min(100%,220px),1fr))] gap-4">
        {agents.map((agent) => (
          <article key={agent.agent} className="panel p-4">
            <div className="mb-4 flex items-start justify-between gap-3">
              <h2 className="text-xl font-black uppercase">{agent.agent}</h2>
              <StatusBadge label={agent.veto_power ? "Veto" : "Vote"} tone={agent.veto_power ? "danger" : "neutral"} />
            </div>
            <p className="text-xs font-black uppercase text-paper/50">Trust Score</p>
            <div className="mt-2 h-4 border-2 border-paper bg-ink">
              <div className="h-full bg-lime" style={{ width: `${Math.round(agent.trust_score * 100)}%` }} />
            </div>
            <p className="mt-2 text-2xl font-black">{Math.round(agent.trust_score * 100)}%</p>
            <p className="mt-4 text-xs font-black uppercase text-paper/50">Authority Weight</p>
            <p className="mt-1 text-xl font-black text-cyan">{agent.authority_weight}</p>
          </article>
        ))}
      </section>
    </main>
  )
}
