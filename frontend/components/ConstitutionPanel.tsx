"use client"

import { motion } from "framer-motion"
import { ScrollText } from "lucide-react"

type ConstitutionPanelProps = {
  constitution?: Record<string, any> | null
}

export function ConstitutionPanel({ constitution }: ConstitutionPanelProps) {
  const rules = constitution?.rules || []
  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <div className="mb-4 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <ScrollText size={18} strokeWidth={3} />
          <h2 className="font-mono text-sm font-black uppercase text-paper/55">Constitution</h2>
        </div>
        <span className="border-2 border-lime px-2 py-1 font-mono text-xs font-black text-lime">v{constitution?.current_version || 1}</span>
      </div>
      <div className="space-y-2">
        {rules.slice(0, 5).map((rule: Record<string, any>) => (
          <div key={rule.rule_id} className="panel-subtle p-3">
            <div className="mb-1 flex items-center justify-between gap-2">
              <p className="font-mono text-xs font-black uppercase text-lime">{rule.rule_id}</p>
              <p className="font-mono text-xs font-black uppercase text-paper/45">{rule.status}</p>
            </div>
            <p className="text-sm leading-5">{rule.text}</p>
          </div>
        ))}
        {!rules.length ? <p className="text-sm text-paper/60">Rules appear after the backend starts.</p> : null}
      </div>
    </motion.section>
  )
}
