"use client"

import { motion } from "framer-motion"
import { Activity } from "lucide-react"

type TracePanelProps = {
  events: Record<string, any>[]
}

export function TracePanel({ events }: TracePanelProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
      className="panel p-4"
    >
      <div className="mb-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity size={18} strokeWidth={3} />
          <h2 className="font-mono text-sm font-black uppercase text-paper/55">Omium Trace Feed</h2>
        </div>
        <span className="border-2 border-lime px-2 py-1 font-mono text-xs font-black text-lime">LIVE</span>
      </div>
      <div className="max-h-[420px] space-y-2 overflow-auto pr-1">
        {events.map((event, index) => (
          <div key={event.event_id || index} className="panel-subtle p-3">
            <div className="flex items-center justify-between gap-3">
              <p className="font-mono text-xs font-black uppercase text-lime">{event.event_type}</p>
              <p className="font-mono text-[11px] text-paper/45">{event.event_id}</p>
            </div>
            <p className="mt-1 text-sm text-paper">{event.message}</p>
            <p className="mt-2 font-mono text-xs uppercase text-paper/45">{event.actor}</p>
          </div>
        ))}
      </div>
    </motion.section>
  )
}
