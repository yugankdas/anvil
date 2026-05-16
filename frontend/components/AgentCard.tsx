"use client"

import { motion } from "framer-motion"
import { Brain, Gauge, Gavel, ShieldAlert, Wrench, Zap } from "lucide-react"
import { StatusBadge } from "./StatusBadge"

type AgentCardProps = {
  output: Record<string, any>
  authority?: Record<string, any>
}

const agentMeta: Record<string, { color: string; icon: any; label: string }> = {
  planner: { color: "border-paper/20", icon: Zap, label: "Planner" },
  risk: { color: "border-redline", icon: ShieldAlert, label: "Risk" },
  reliability: { color: "border-paper/30", icon: Gauge, label: "Reliability" },
  governance: { color: "border-lime", icon: Gavel, label: "Governance" },
  executor: { color: "border-lime", icon: Wrench, label: "Executor" }
}

export function AgentCard({ output, authority }: AgentCardProps) {
  const meta = agentMeta[output.agent] || { color: "border-paper", icon: Brain, label: output.agent }
  const Icon = meta.icon
  const confidence = typeof output.confidence === "number" ? Math.round(output.confidence * 100) : null
  const effective = authority?.effective_authority ? Math.round(authority.effective_authority * 1000) / 10 : null

  return (
    <motion.article
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -3, borderColor: output.veto_request ? "#FF4444" : "#C8F135" }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className={`panel min-w-0 p-4 ${meta.color}`}
    >
      <div className="flex min-w-0 items-start justify-between gap-3">
        <div className="flex min-w-0 items-center gap-3">
          <span className="grid h-10 w-10 shrink-0 place-items-center border-2 border-paper/40 bg-ink">
            <Icon size={20} strokeWidth={3} />
          </span>
          <div className="min-w-0">
            <h3 className="break-words text-base font-black uppercase tracking-normal">{meta.label}</h3>
            <p className="max-w-full break-all font-mono text-xs uppercase text-paper/45">
              {output.vote || output.approved_action || "institutional role"}
            </p>
          </div>
        </div>
        <div className="shrink-0">
          {output.veto_request ? <StatusBadge label="Veto" tone="danger" /> : confidence ? <StatusBadge label={`${confidence}%`} tone="neutral" /> : null}
        </div>
      </div>

      <p className="mt-4 overflow-wrap-anywhere text-sm leading-6 text-paper">{output.position}</p>
      <p className="mt-3 overflow-wrap-anywhere text-xs leading-5 text-paper/65">{output.reasoning_summary}</p>

      {effective !== null ? (
        <div className="mt-4">
          <div className="flex justify-between font-mono text-xs font-bold uppercase text-paper/45">
            <span>Authority</span>
            <span>{effective}%</span>
          </div>
          <div className="mt-2 h-3 border-2 border-paper/25 bg-ink">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${Math.min(effective * 2.5, 100)}%` }}
              transition={{ duration: 0.65, ease: [0.22, 1, 0.36, 1] }}
              className="h-full bg-lime"
            />
          </div>
        </div>
      ) : null}
    </motion.article>
  )
}
