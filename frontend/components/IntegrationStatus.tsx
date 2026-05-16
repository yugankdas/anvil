"use client"

import { Cable } from "lucide-react"
import { motion } from "framer-motion"
import { StatusBadge } from "./StatusBadge"

type IntegrationStatusProps = {
  status?: Record<string, any> | null
}

const labels: Record<string, string> = {
  github: "GitHub",
  discord: "Discord",
  slack: "Slack",
  llm_agents: "LLM Agents",
  web_search: "Web Search",
  groq: "Groq",
  openai: "OpenAI",
  omium: "Omium"
}

export function IntegrationStatus({ status }: IntegrationStatusProps) {
  const entries = Object.entries(status || {})

  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <div className="mb-4 flex items-center gap-2">
        <Cable size={18} strokeWidth={3} />
        <h2 className="font-mono text-sm font-black uppercase text-paper/55">Integrations</h2>
      </div>
      <div className="space-y-2">
        {entries.map(([key, value]) => {
          const live = Boolean(value.enabled || value.configured)
          return (
            <div key={key} className="flex items-center justify-between gap-3 border-2 border-paper/20 bg-panel2 p-2">
              <div>
                <p className="font-mono text-xs font-black uppercase">{labels[key] || key}</p>
                <p className="font-mono text-[11px] uppercase text-paper/45">
                  {value.provider || value.mode || value.project || value.model || "optional"}
                </p>
              </div>
              <StatusBadge label={live ? "Ready" : "Sim"} tone={live ? "ok" : "neutral"} />
            </div>
          )
        })}
        {!entries.length ? <p className="text-sm text-paper/60">Integration status appears when the API is online.</p> : null}
      </div>
    </motion.section>
  )
}
